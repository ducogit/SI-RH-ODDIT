
from datetime import date, datetime

from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.modules.notifications import repository
from app.modules.notifications.email import envoyer_email


ROLES_RESPONSABLES = ["RH", "responsable"]


# =====================================================
# CREATION D'UNE NOTIFICATION
# =====================================================

def creer_notification(
    db: Session,
    utilisateur,
    categorie: str,
    titre: str,
    message: str,
    cle_evenement: str | None = None
):
    if cle_evenement:
        existante = repository.get_by_event_key(
            db, cle_evenement
        )
        if existante:
            return existante

    try:
        notification = repository.create(
            db,
            {
                "utilisateur_id": utilisateur.id,
                "categorie": categorie,
                "titre": titre,
                "message": message,
                "cle_evenement": cle_evenement
            }
        )

        db.commit()
        db.refresh(notification)

    except IntegrityError:
        db.rollback()

        if cle_evenement:
            return repository.get_by_event_key(
                db, cle_evenement
            )

        raise

    except SQLAlchemyError:
        db.rollback()
        raise

    # Envoi de l'email après l'enregistrement interne
    if utilisateur.email:
        envoyer_email(
            utilisateur.email,
            titre,
            message
        )

    return notification


# =====================================================
# NOTIFIER PLUSIEURS UTILISATEURS SELON LEUR ROLE
# =====================================================

def notifier_roles(
    db: Session,
    roles: list[str],
    categorie: str,
    titre: str,
    message: str,
    cle_evenement: str | None = None
):
    utilisateurs = repository.get_utilisateurs_par_roles(
        db, roles
    )

    notifications = []

    for utilisateur in utilisateurs:

        cle = (
            f"{cle_evenement}:utilisateur:{utilisateur.id}"
            if cle_evenement else None
        )

        notification = creer_notification(
            db,
            utilisateur,
            categorie,
            titre,
            message,
            cle
        )

        notifications.append(notification)

    return notifications


# =====================================================
# NOTIFICATION : NOUVELLE DEMANDE DE CONGE
# =====================================================

def notifier_demande_conge(db: Session, conge):

    employe = conge.employe

    message = (
        f"{employe.prenom} {employe.nom} a déposé une demande "
        f"de {conge.type_conge} du {conge.date_debut} "
        f"au {conge.date_fin}."
    )

    return notifier_roles(
        db,
        ROLES_RESPONSABLES,
        "conge",
        "Nouvelle demande de congé",
        message,
        f"conge:{conge.id}:demande"
    )


# =====================================================
# NOTIFICATION : DECISION DE CONGE
# =====================================================


def notifier_decision_conge(db: Session, conge):

    utilisateurs = conge.employe.utilisateur

    if not utilisateurs:
        return None

    message = (
        f"Votre demande de congé du {conge.date_debut} "
        f"au {conge.date_fin} a été {conge.statut}."
    )

    if conge.commentaire_decision:
        message += (
            f"\nCommentaire : {conge.commentaire_decision}"
        )

    notifications = []

    for utilisateur in utilisateurs:

        if not utilisateur.actif:
            continue

        notification = creer_notification(
            db,
            utilisateur,
            "conge",
            "Décision concernant votre congé",
            message,
            f"conge:{conge.id}:decision:utilisateur:{utilisateur.id}"
        )

        notifications.append(notification)

    return notifications

# =====================================================
# ALERTES AUTOMATIQUES : EXPIRATION DES CONTRATS
# =====================================================

def verifier_expiration_contrats(db: Session):

    from app.modules.contrats.models import Contrat

    aujourd_hui = date.today()

    contrats = (
        db.query(Contrat)
        .filter(Contrat.date_fin.isnot(None))
        .all()
    )

    nombre = 0

    for contrat in contrats:

        jours_restants = (
            contrat.date_fin - aujourd_hui
        ).days

        # Alertes à 30, 15 et 7 jours.
        # Alerte le jour de l'expiration.
        # Alerte également si le contrat est déjà expiré.
        if (
            jours_restants not in [30, 15, 7]
            and jours_restants > 0
        ):
            continue

        employe = contrat.employe

        if not employe:
            continue

        # Construction du message
        if jours_restants < 0:

            titre = "Contrat expiré"

            message = (
                f"Le contrat de {employe.prenom} "
                f"{employe.nom} a expiré le "
                f"{contrat.date_fin}."
            )

            cle = f"contrat:{contrat.id}:expire"

        elif jours_restants == 0:

            titre = "Contrat arrivant à expiration"

            message = (
                f"Le contrat de {employe.prenom} "
                f"{employe.nom} arrive à échéance aujourd'hui."
            )

            cle = f"contrat:{contrat.id}:expiration:0"

        else:

            titre = "Expiration prochaine d'un contrat"

            message = (
                f"Le contrat de {employe.prenom} "
                f"{employe.nom} expire dans "
                f"{jours_restants} jours "
                f"(le {contrat.date_fin})."
            )

            cle = (
                f"contrat:{contrat.id}:expiration:"
                f"{jours_restants}"
            )

        # Destinataires RH et responsables
        destinataires = repository.get_utilisateurs_par_roles(
            db, ROLES_RESPONSABLES
        )

        # Ajouter le compte de l'employé concerné
        utilisateur_employe = employe.utilisateur

        if (
            utilisateur_employe
            and utilisateur_employe.actif
            and utilisateur_employe not in destinataires
        ):
            destinataires.append(utilisateur_employe)

        # Création des notifications
        for destinataire in destinataires:

            notification = creer_notification(
                db,
                destinataire,
                "contrat",
                titre,
                message,
                f"{cle}:utilisateur:{destinataire.id}"
            )

            if notification:
                nombre += 1

    return nombre


# =====================================================
# ALERTES ADMINISTRATIVES
# =====================================================

def creer_alerte_administrative(
    db: Session,
    titre: str,
    message: str,
    destinataire_id: int | None = None,
    destinataire_role: str | None = None
):

    # Notification destinée à un utilisateur précis
    if destinataire_id:

        utilisateur = repository.get_utilisateur(
            db, destinataire_id
        )

        if not utilisateur:
            raise HTTPException(
                status_code=404,
                detail="Destinataire introuvable"
            )

        return [
            creer_notification(
                db,
                utilisateur,
                "administrative",
                titre,
                message
            )
        ]

    # Notification destinée à un rôle précis
    if destinataire_role:

        return notifier_roles(
            db,
            [destinataire_role],
            "administrative",
            titre,
            message
        )

    # Par défaut : administrateurs et RH
    return notifier_roles(
        db,
        ["admin", "RH"],
        "administrative",
        titre,
        message
    )


# =====================================================
# CONSULTER MES NOTIFICATIONS
# =====================================================

def get_mes_notifications(
    db: Session,
    utilisateur_id: int,
    skip: int = 0,
    limit: int = 20
):

    return repository.get_by_utilisateur(
        db,
        utilisateur_id,
        skip,
        limit
    )


# =====================================================
# NOMBRE DE NOTIFICATIONS NON LUES
# =====================================================

def get_nombre_non_lues(
    db: Session,
    utilisateur_id: int
):

    return repository.count_non_lues(
        db,
        utilisateur_id
    )


# =====================================================
# MARQUER UNE NOTIFICATION COMME LUE
# =====================================================

def marquer_lue(
    db: Session,
    notification_id: int,
    utilisateur_id: int
):

    notification = repository.get_by_id(
        db, notification_id
    )

    if not notification:
        raise HTTPException(
            status_code=404,
            detail="Notification introuvable"
        )

    if notification.utilisateur_id != utilisateur_id:
        raise HTTPException(
            status_code=403,
            detail="Cette notification ne vous appartient pas"
        )

    if not notification.lu:

        try:

            repository.update(
                db,
                notification,
                {
                    "lu": True,
                    "date_lecture": datetime.now()
                }
            )

            db.commit()
            db.refresh(notification)

        except SQLAlchemyError:

            db.rollback()

            raise HTTPException(
                status_code=500,
                detail="Erreur lors de la mise à jour"
            )

    return notification


# =====================================================
# MARQUER TOUTES LES NOTIFICATIONS COMME LUES
# =====================================================

def marquer_tout_lu(
    db: Session,
    utilisateur_id: int
):

    try:

        repository.marquer_toutes_lues(
            db,
            utilisateur_id
        )

        db.commit()

        return {
            "message": "Toutes les notifications sont lues"
        }

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Erreur lors de la mise à jour"
        )
