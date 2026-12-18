
from datetime import datetime
from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.modules.conges import repository
from app.modules.notifications import service as notification_service


def creer_demande(db: Session, utilisateur, donnees):
    if not utilisateur.employe_id:
        raise HTTPException(
            status_code=400,
            detail="Aucun employé n'est associé à ce compte"
        )

    chevauchement = repository.existe_chevauchement(
        db,
        utilisateur.employe_id,
        donnees.date_debut,
        donnees.date_fin
    )

    if chevauchement:
        raise HTTPException(
            status_code=409,
            detail="Une demande de congé existe déjà sur cette période"
        )

    try:
        conge = repository.create(
            db,
            {
                "employe_id": utilisateur.employe_id,
                "type_conge": donnees.type_conge,
                "date_debut": donnees.date_debut,
                "date_fin": donnees.date_fin,
                "motif": donnees.motif,
                "statut": "en_attente"
            }
        )

        db.commit()
        db.refresh(conge)
        notification_service.notifier_demande_conge(db, conge)
        return conge

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erreur lors de la création de la demande"
        )


def get_mes_demandes(
    db: Session,
    utilisateur,
    skip: int = 0,
    limit: int = 20
):
    if not utilisateur.employe_id:
        raise HTTPException(
            status_code=400,
            detail="Aucun employé associé à ce compte"
        )

    return repository.get_by_employe(
        db, utilisateur.employe_id, skip, limit
    )


def get_toutes_les_demandes(
    db: Session,
    skip: int = 0,
    limit: int = 20
):
    return repository.get_all(db, skip, limit)


def get_demande(db: Session, conge_id: int):
    conge = repository.get_by_id(db, conge_id)

    if not conge:
        raise HTTPException(
            status_code=404,
            detail="Demande de congé introuvable"
        )

    return conge


def prendre_decision(
    db: Session,
    conge_id: int,
    utilisateur,
    donnees
):
    conge = get_demande(db, conge_id)

    if conge.statut != "en_attente":
        raise HTTPException(
            status_code=409,
            detail="Cette demande a déjà été traitée"
        )

    try:
        repository.update(
            db,
            conge,
            {
                "statut": donnees.decision,
                "commentaire_decision": donnees.commentaire_decision,
                "valide_par_id": utilisateur.id,
                "date_decision": datetime.now()
            }
        )

        db.commit()
        db.refresh(conge)
        notification_service.notifier_decision_conge(db, conge)
        return conge

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erreur lors du traitement de la demande"
        )


def annuler_demande(db: Session, conge_id: int, utilisateur):
    conge = get_demande(db, conge_id)

    if conge.employe_id != utilisateur.employe_id:
        raise HTTPException(
            status_code=403,
            detail="Vous ne pouvez pas annuler cette demande"
        )

    if conge.statut != "en_attente":
        raise HTTPException(
            status_code=409,
            detail="Seules les demandes en attente peuvent être annulées"
        )

    try:
        repository.update(db, conge, {"statut": "annule"})
        db.commit()
        db.refresh(conge)
        return conge

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Erreur lors de l'annulation"
        )
