
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.modules.utilisateur.models import (
    Utilisateur,
    RefreshToken
)


# ==========================================
# GESTION DES UTILISATEURS
# ==========================================

# 1. Récupérer tous les utilisateurs
def get_all(db: Session):
    return db.query(Utilisateur).all()


# 2. Récupérer un utilisateur par son ID
def get_by_id(db: Session, utilisateur_id: int):
    return db.query(Utilisateur).filter(
        Utilisateur.id == utilisateur_id
    ).first()


# 3. Récupérer un utilisateur par son email
def get_by_email(db: Session, email: str):
    return db.query(Utilisateur).filter(
        Utilisateur.email == email
    ).first()


# 4. Créer un utilisateur
def create(db: Session, donnees):
    nouvel_utilisateur = Utilisateur(**donnees)

    db.add(nouvel_utilisateur)

    return nouvel_utilisateur


# 5. Modifier un utilisateur
def update(db: Session, utilisateur, modifications):
    for champ, valeur in modifications.items():
        setattr(utilisateur, champ, valeur)

    return utilisateur


# 6. Supprimer un utilisateur
def delete(db: Session, utilisateur):
    db.delete(utilisateur)


# ==========================================
# GESTION DES REFRESH TOKENS
# ==========================================

# 7. Enregistrer un Refresh Token
def create_refresh_token(
    db: Session,
    utilisateur_id: int,
    jti: str,
    expiration
):
    nouveau_token = RefreshToken(
        utilisateur_id=utilisateur_id,
        jti=jti,
        date_expiration=expiration
    )

    db.add(nouveau_token)

    return nouveau_token


# 8. Récupérer un Refresh Token par son JTI
# Verrouiller la ligne pendant la transaction
def get_refresh_token_by_jti(
    db: Session,
    jti: str
):
    return db.query(RefreshToken).filter(
        RefreshToken.jti == jti
    ).with_for_update().first()


# 9. Révoquer un Refresh Token
def revoke_refresh_token(
    db: Session,
    refresh_token
):
    refresh_token.date_revocation = datetime.now(
        timezone.utc
    ).replace(tzinfo=None)

    return refresh_token
