
from fastapi import (
    APIRouter,
    Depends,
    Response,
    Request,
    HTTPException,
    status
)

from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm

from app.modules.utilisateur import service, schemas, repository
from app.config.database import get_db

from app.core.security import (
    creer_access_token,
    creer_refresh_token,
    verifier_refresh_token
)


router = APIRouter(
    prefix="/utilisateurs",
    tags=["Utilisateurs"]
)


# ==========================================
# GESTION DES UTILISATEURS
# ==========================================

# 1. Récupérer tous les utilisateurs
@router.get(
    "/",
    response_model=list[schemas.UtilisateurResponse],
    status_code=status.HTTP_200_OK
)
def get_utilisateurs(
    db: Session = Depends(get_db)
):
    return service.get_utilisateurs(db)


# 2. Récupérer un utilisateur par son ID
@router.get(
    "/{utilisateur_id}",
    response_model=schemas.UtilisateurResponse,
    status_code=status.HTTP_200_OK
)
def get_utilisateur(
    utilisateur_id: int,
    db: Session = Depends(get_db)
):
    return service.get_utilisateur(db, utilisateur_id)


# 3. Créer un utilisateur
@router.post(
    "/",
    response_model=schemas.UtilisateurResponse,
    status_code=status.HTTP_201_CREATED
)
def creer_utilisateur(
    donnees: schemas.UtilisateurCreate,
    db: Session = Depends(get_db)
):
    return service.creer_utilisateur(db, donnees)


# 4. Modifier un utilisateur
@router.patch(
    "/{utilisateur_id}",
    response_model=schemas.UtilisateurResponse,
    status_code=status.HTTP_200_OK
)
def modifier_utilisateur(
    utilisateur_id: int,
    donnees: schemas.UtilisateurUpdate,
    db: Session = Depends(get_db)
):
    return service.modifier_utilisateur(
        db,
        utilisateur_id,
        donnees
    )


# 5. Supprimer un utilisateur
@router.delete(
    "/{utilisateur_id}",
    status_code=status.HTTP_200_OK
)
def supprimer_utilisateur(
    utilisateur_id: int,
    db: Session = Depends(get_db)
):
    return service.supprimer_utilisateur(db, utilisateur_id)


# ==========================================
# AUTHENTIFICATION
# ==========================================

# 6. CONNEXION
@router.post(
    "/login",
    status_code=status.HTTP_200_OK,
    tags=["Authentification"]
)
def connexion_utilisateur(
    response: Response,
    donnees: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    # 1. Vérifier les identifiants
    utilisateur = service.authentifier_utilisateur(
        db,
        donnees.username,
        donnees.password
    )

    # 2. Créer l'Access Token
    access_token = creer_access_token(
        utilisateur.id,
        utilisateur.role
    )

    # 3. Créer le Refresh Token
    refresh_token, jti, expiration = creer_refresh_token(
        utilisateur.id
    )

    # 4. Enregistrer le Refresh Token en base
    service.enregistrer_refresh_token(
        db,
        utilisateur.id,
        jti,
        expiration.replace(tzinfo=None)
    )

    # 5. Placer le Refresh Token dans un cookie sécurisé
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        secure=False,  # À mettre à True en production HTTPS
        samesite="lax",
        max_age=7 * 24 * 60 * 60,
        path="/utilisateurs"
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


# ==========================================
# 7. RENOUVELLEMENT AVEC ROTATION
# ==========================================

@router.post(
    "/refresh",
    status_code=status.HTTP_200_OK,
    tags=["Authentification"]
)
def renouveler_tokens(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):

    # 1. Récupérer le Refresh Token dans le cookie
    refresh_token = request.cookies.get("refresh_token")

    if not refresh_token:
        raise HTTPException(
            status_code=401,
            detail="Refresh Token absent"
        )

    # 2. Vérifier la signature et l'expiration du JWT
    payload = verifier_refresh_token(refresh_token)

    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Refresh Token invalide ou expiré"
        )

    # 3. Récupérer les informations du JWT
    utilisateur_id = payload.get("sub")
    ancien_jti = payload.get("jti")

    if not utilisateur_id or not ancien_jti:
        raise HTTPException(
            status_code=401,
            detail="Refresh Token incomplet"
        )

    # 4. Convertir l'identifiant en entier
    try:
        utilisateur_id = int(utilisateur_id)

    except (ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Refresh Token invalide"
        )

    # 5. Effectuer la rotation en base de données
    utilisateur, nouveau_refresh_token = service.renouveler_session(
        db,
        utilisateur_id,
        ancien_jti
    )

    # 6. Créer un nouvel Access Token
    nouveau_access_token = creer_access_token(
        utilisateur.id,
        utilisateur.role
    )

    # 7. Remplacer l'ancien cookie par le nouveau
    response.set_cookie(
        key="refresh_token",
        value=nouveau_refresh_token,
        httponly=True,
        secure=False,  # À mettre à True en production HTTPS
        samesite="lax",
        max_age=7 * 24 * 60 * 60,
        path="/utilisateurs"
    )

    return {
        "access_token": nouveau_access_token,
        "token_type": "bearer"
    }


# ==========================================
# 8. DÉCONNEXION
# ==========================================

@router.post(
    "/logout",
    status_code=status.HTTP_200_OK,
    tags=["Authentification"]
)
def deconnexion_utilisateur(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):

    # 1. Récupérer le Refresh Token
    refresh_token = request.cookies.get("refresh_token")

    if refresh_token:

        # 2. Vérifier le JWT
        payload = verifier_refresh_token(refresh_token)

        if payload:

            jti = payload.get("jti")

            if jti:

                # 3. Rechercher le token en base
                token_db = repository.get_refresh_token_by_jti(
                    db,
                    jti
                )

                # 4. Révoquer le token s'il est encore actif
                if token_db and token_db.date_revocation is None:
                    service.revoquer_refresh_token(
                        db,
                        token_db
                    )

    # 5. Supprimer le cookie du navigateur
    response.delete_cookie(
        key="refresh_token",
        path="/utilisateurs",
        httponly=True,
        secure=False,
        samesite="lax"
    )

    return {
        "message": "Déconnexion réussie"
    }
 