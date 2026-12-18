
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.dependencies import (
    get_utilisateur_connecte,
    verifier_role
)
from app.modules.notifications import service
from app.modules.notifications.schemas import (
    NotificationResponse,
    NotificationAdministrativeCreate
)

router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)


@router.get("/mes-notifications", response_model=list[NotificationResponse])
def mes_notifications(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    utilisateur=Depends(get_utilisateur_connecte)
):
    return service.get_mes_notifications(
        db, utilisateur.id, skip, limit
    )


@router.get("/non-lues")
def nombre_non_lues(
    db: Session = Depends(get_db),
    utilisateur=Depends(get_utilisateur_connecte)
):
    return {
        "nombre": service.get_nombre_non_lues(
            db, utilisateur.id
        )
    }


@router.patch("/{notification_id}/lire", response_model=NotificationResponse)
def lire_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(get_utilisateur_connecte)
):
    return service.marquer_lue(
        db, notification_id, utilisateur.id
    )


@router.patch("/lire-tout")
def lire_toutes_les_notifications(
    db: Session = Depends(get_db),
    utilisateur=Depends(get_utilisateur_connecte)
):
    return service.marquer_tout_lu(
        db, utilisateur.id
    )


@router.post("/administratives", status_code=201)
def creer_alerte_administrative(
    donnees: NotificationAdministrativeCreate,
    db: Session = Depends(get_db),
    utilisateur=Depends(verifier_role(["admin", "RH"]))
):
    return service.creer_alerte_administrative(
        db,
        donnees.titre,
        donnees.message,
        donnees.destinataire_id,
        donnees.destinataire_role
    )
@router.post("/tester-expiration-contrats")
def tester_expiration_contrats(
    db: Session = Depends(get_db),
    utilisateur=Depends(verifier_role(["admin", "RH"]))
):
    nombre = service.verifier_expiration_contrats(db)

    return {
        "message": "Vérification terminée",
        "notifications_traitees": nombre
    }