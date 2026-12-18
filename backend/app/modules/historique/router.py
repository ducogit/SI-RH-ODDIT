from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.dependencies import verifier_role
from app.modules.historique import service
from app.modules.historique.schemas import HistoriqueResponse


router = APIRouter(
    prefix="/historiques",
    tags=["Historiques"]
)

roles_historique = ["admin", "RH"]


@router.get("/", response_model=list[HistoriqueResponse])
def get_tous_les_historiques(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    utilisateur=Depends(verifier_role(roles_historique))
):
    return service.get_tous_les_historiques(db, page, limit)


@router.get("/utilisateur/{utilisateur_id}",
            response_model=list[HistoriqueResponse])
def get_historique_utilisateur(
    utilisateur_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    utilisateur=Depends(verifier_role(roles_historique))
):
    return service.get_historique_utilisateur(
        db, utilisateur_id, page, limit
    )


@router.get("/employe/{employe_id}",
            response_model=list[HistoriqueResponse])
def get_historique_employe(
    employe_id: int,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db),
    utilisateur=Depends(verifier_role(roles_historique))
):
    return service.get_historique_employe(
        db, employe_id, page, limit
    )


@router.get("/{historique_id}", response_model=HistoriqueResponse)
def get_historique(
    historique_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(verifier_role(roles_historique))
):
    return service.get_historique(db, historique_id)