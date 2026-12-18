
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from pwdlib import PasswordHash
from jose import jwt, JWTError

from app.config.settings import settings


password_hash = PasswordHash.recommended()

# Durée de validité du Refresh Token
REFRESH_TOKEN_EXPIRE_DAYS = 7


# 1. Hacher un mot de passe
def hasher_mot_de_passe(mot_de_passe: str):
    return password_hash.hash(mot_de_passe)


# 2. Vérifier un mot de passe
def verifier_mot_de_passe(
    mot_de_passe: str,
    mot_de_passe_hache: str
):
    return password_hash.verify(
        mot_de_passe,
        mot_de_passe_hache
    )


# 3. Créer un Access Token
def creer_access_token(
    utilisateur_id: int,
    role: str
):
    maintenant = datetime.now(timezone.utc)

    expiration = maintenant + timedelta(
        minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(utilisateur_id),
        "role": role,
        "type": "access",
        "iat": maintenant,
        "exp": expiration
    }

    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )


# 4. Créer un Refresh Token avec un JTI unique
def creer_refresh_token(
    utilisateur_id: int
):
    maintenant = datetime.now(timezone.utc)

    expiration = maintenant + timedelta(
        days=REFRESH_TOKEN_EXPIRE_DAYS
    )

    # Générer un identifiant unique
    jti = str(uuid4())

    payload = {
        "sub": str(utilisateur_id),
        "jti": jti,
        "type": "refresh",
        "iat": maintenant,
        "exp": expiration
    }

    token = jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )

    # Retourner le token, son identifiant et sa date d'expiration
    return token, jti, expiration


# 5. Vérifier un Access Token
def verifier_access_token(token: str):
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        if payload.get("type") != "access":
            return None

        return payload

    except JWTError:
        return None


# 6. Vérifier un Refresh Token
def verifier_refresh_token(token: str):
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        if payload.get("type") != "refresh":
            return None

        # Un Refresh Token doit obligatoirement avoir un JTI
        if not payload.get("jti"):
            return None

        return payload

    except JWTError:
        return None
