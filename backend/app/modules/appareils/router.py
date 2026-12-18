from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.dependencies import verifier_role
from app.modules.appareils import repository, service
from app.modules.appareils.schemas import AppareilResponse


router = APIRouter(
    prefix="/appareils",
    tags=["Appareils"]
)


@router.get(
    "/",
    response_model=list[AppareilResponse]
)
def lister_appareils(
    db: Session = Depends(get_db),
    utilisateur=Depends(verifier_role(["admin"]))
):
    return repository.get_all(db)


@router.patch(
    "/{appareil_id}/revoquer",
    response_model=AppareilResponse
)
def revoquer(
    appareil_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(verifier_role(["admin"]))
):
    appareil = service.revoquer_appareil(db, appareil_id)

    if not appareil:
        raise HTTPException(
            status_code=404,
            detail="Appareil introuvable"
        )

    return appareil