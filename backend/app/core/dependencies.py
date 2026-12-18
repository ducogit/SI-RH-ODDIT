
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.security import verifier_access_token
from app.modules.utilisateur import service


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/utilisateurs/login"
)


def get_utilisateur_connecte(

        
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    # 1. Vérifier le JWT
    payload = verifier_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token invalide ou expiré",
            headers={"WWW-Authenticate": "Bearer"}
        )

    # 2. Récupérer l'identifiant utilisateur
    utilisateur_id = payload.get("sub")

    if utilisateur_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identifiant utilisateur absent du token"
        )

    # 3. Rechercher l'utilisateur dans MySQL
    try:
        utilisateur = service.get_utilisateur(
            db,
            int(utilisateur_id)
        )

    except (HTTPException, ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Utilisateur introuvable ou token invalide"
        )

    # 4. Vérifier si le compte est actif
    if not utilisateur.actif:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Compte utilisateur désactivé"
        )

    # 5. Retourner l'utilisateur authentifié
    return utilisateur



def verifier_role(roles_autorises: list[str]):

    def verification(
        utilisateur = Depends(get_utilisateur_connecte)
    ):

        if utilisateur.role not in roles_autorises:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Vous n'avez pas les permissions nécessaires"
            )

        return utilisateur

    return verification