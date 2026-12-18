
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from fastapi import HTTPException
from datetime import datetime, timezone

from app.modules.utilisateur import repository
from app.modules.employes import repository as employe_repository

from app.core.security import (
    creer_refresh_token,
    hasher_mot_de_passe,
    verifier_mot_de_passe
)


# ==========================================
# GESTION DES UTILISATEURS
# ==========================================

# 1. Récupérer tous les utilisateurs
def get_utilisateurs(db: Session):
    return repository.get_all(db)


# 2. Récupérer un utilisateur par son ID
def get_utilisateur(db: Session, utilisateur_id: int):
    utilisateur = repository.get_by_id(db, utilisateur_id)

    if utilisateur is None:
        raise HTTPException(
            status_code=404,
            detail="Utilisateur introuvable"
        )

    return utilisateur


# 3. Créer un utilisateur
def creer_utilisateur(db: Session, donnees):

    employe = employe_repository.get_by_id(
        db,
        donnees.employe_id
    )

    if employe is None:
        raise HTTPException(
            status_code=404,
            detail="Employé introuvable"
        )

    utilisateur_existant = repository.get_by_email(
        db,
        donnees.email
    )

    if utilisateur_existant:
        raise HTTPException(
            status_code=409,
            detail="Cette adresse email est déjà utilisée"
        )

    try:
        donnees_utilisateur = donnees.model_dump()

        donnees_utilisateur["mot_de_passe"] = hasher_mot_de_passe(
            donnees.mot_de_passe
        )

        nouvel_utilisateur = repository.create(
            db,
            donnees_utilisateur
        )

        db.commit()
        db.refresh(nouvel_utilisateur)

        return nouvel_utilisateur

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Une donnée existe déjà ou viole une contrainte"
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Erreur lors de la création de l'utilisateur"
        )


# 4. Modifier un utilisateur
def modifier_utilisateur(
    db: Session,
    utilisateur_id: int,
    donnees
):
    utilisateur = get_utilisateur(db, utilisateur_id)

    modifications = donnees.model_dump(exclude_unset=True)

    nouvel_email = modifications.get("email")

    if nouvel_email and nouvel_email != utilisateur.email:

        utilisateur_existant = repository.get_by_email(
            db,
            nouvel_email
        )

        if utilisateur_existant:
            raise HTTPException(
                status_code=409,
                detail="Cette adresse email est déjà utilisée"
            )

    nouveau_mot_de_passe = modifications.get("mot_de_passe")

    if nouveau_mot_de_passe:
        modifications["mot_de_passe"] = hasher_mot_de_passe(
            nouveau_mot_de_passe
        )

    try:
        repository.update(
            db,
            utilisateur,
            modifications
        )

        db.commit()
        db.refresh(utilisateur)

        return utilisateur

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Impossible de modifier cet utilisateur : donnée déjà utilisée"
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Erreur lors de la modification de l'utilisateur"
        )


# 5. Supprimer un utilisateur
def supprimer_utilisateur(db: Session, utilisateur_id: int):

    utilisateur = get_utilisateur(db, utilisateur_id)

    try:
        repository.delete(db, utilisateur)

        db.commit()

        return {
            "message": "Utilisateur supprimé avec succès"
        }

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Erreur lors de la suppression de l'utilisateur"
        )


# ==========================================
# AUTHENTIFICATION
# ==========================================

# 6. Authentifier un utilisateur
def authentifier_utilisateur(
    db: Session,
    email: str,
    mot_de_passe: str
):
    utilisateur = repository.get_by_email(db, email)

    if utilisateur is None:
        raise HTTPException(
            status_code=401,
            detail="Email ou mot de passe incorrect"
        )

    if not utilisateur.actif:
        raise HTTPException(
            status_code=403,
            detail="Ce compte est désactivé"
        )

    mot_de_passe_valide = verifier_mot_de_passe(
        mot_de_passe,
        utilisateur.mot_de_passe
    )

    if not mot_de_passe_valide:
        raise HTTPException(
            status_code=401,
            detail="Email ou mot de passe incorrect"
        )

    return utilisateur


# ==========================================
# GESTION DES REFRESH TOKENS
# ==========================================

# 7.1 Enregistrer un Refresh Token
def enregistrer_refresh_token(
    db: Session,
    utilisateur_id: int,
    jti: str,
    expiration
):
    try:
        nouveau_token = repository.create_refresh_token(
            db,
            utilisateur_id,
            jti,
            expiration
        )

        db.commit()
        db.refresh(nouveau_token)

        return nouveau_token

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Ce Refresh Token existe déjà"
        )

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Erreur lors de l'enregistrement du Refresh Token"
        )


# 7.2 Vérifier un Refresh Token enregistré
def verifier_refresh_token_enregistre(
    db: Session,
    jti: str
):
    token = repository.get_refresh_token_by_jti(
        db,
        jti
    )

    if token is None:
        raise HTTPException(
            status_code=401,
            detail="Refresh Token introuvable"
        )

    if token.date_revocation is not None:
        raise HTTPException(
            status_code=401,
            detail="Refresh Token révoqué"
        )

    maintenant = datetime.now(timezone.utc).replace(tzinfo=None)

    if token.date_expiration <= maintenant:
        raise HTTPException(
            status_code=401,
            detail="Refresh Token expiré"
        )

    return token


# 7.3 Révoquer un Refresh Token
def revoquer_refresh_token(
    db: Session,
    token
):
    try:
        repository.revoke_refresh_token(
            db,
            token
        )

        db.commit()

        return True

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Erreur lors de la révocation du Refresh Token"
        )


# 7.4 Renouveler une session avec rotation
def renouveler_session(
    db: Session,
    utilisateur_id: int,
    ancien_jti: str
):
    try:

        # 1. Retrouver l'ancien token
        ancien_token = repository.get_refresh_token_by_jti(
            db,
            ancien_jti
        )

        if ancien_token is None:
            raise HTTPException(
                status_code=401,
                detail="Refresh Token introuvable"
            )

        # 2. Vérifier la révocation
        if ancien_token.date_revocation is not None:
            raise HTTPException(
                status_code=401,
                detail="Refresh Token déjà révoqué"
            )

        # 3. Vérifier l'expiration
        maintenant = datetime.now(timezone.utc).replace(tzinfo=None)

        if ancien_token.date_expiration <= maintenant:
            raise HTTPException(
                status_code=401,
                detail="Refresh Token expiré"
            )

        # 4. Vérifier le propriétaire
        if ancien_token.utilisateur_id != utilisateur_id:
            raise HTTPException(
                status_code=401,
                detail="Refresh Token invalide"
            )

        # 5. Vérifier le compte utilisateur
        utilisateur = repository.get_by_id(
            db,
            utilisateur_id
        )

        if utilisateur is None or not utilisateur.actif:
            raise HTTPException(
                status_code=401,
                detail="Utilisateur invalide ou désactivé"
            )

        # 6. Révoquer l'ancien token
        repository.revoke_refresh_token(
            db,
            ancien_token
        )

        # 7. Créer le nouveau Refresh Token
        nouveau_token, nouveau_jti, expiration = creer_refresh_token(
            utilisateur.id
        )

        # 8. Enregistrer le nouveau Refresh Token
        repository.create_refresh_token(
            db,
            utilisateur.id,
            nouveau_jti,
            expiration.replace(tzinfo=None)
        )

        # 9. Valider les deux opérations ensemble
        db.commit()

        return utilisateur, nouveau_token

    except HTTPException:
        db.rollback()
        raise

    except SQLAlchemyError:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Erreur lors du renouvellement de la session"
        )
