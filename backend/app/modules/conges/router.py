
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.dependencies import (
    get_utilisateur_connecte,
    verifier_role
)
from app.modules.conges import service
from app.modules.conges.schemas import (
    CongeCreate,
    CongeDecision,
    CongeResponse
)

router = APIRouter(
    prefix="/conges",
    tags=["Gestion des congés"]
)


# Déposer une demande
@router.post(
    "/",
    response_model=CongeResponse,
    status_code=201
)
def creer_demande(
    donnees: CongeCreate,
    db: Session = Depends(get_db),
    utilisateur=Depends(get_utilisateur_connecte)
):
    return service.creer_demande(db, utilisateur, donnees)


# Voir ses propres demandes
@router.get(
    "/mes-demandes",
    response_model=list[CongeResponse]
)
def mes_demandes(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    utilisateur=Depends(get_utilisateur_connecte)
):
    return service.get_mes_demandes(
        db, utilisateur, skip, limit
    )


# Voir toutes les demandes : RH et responsable
@router.get(
    "/",
    response_model=list[CongeResponse]
)
def toutes_les_demandes(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    utilisateur=Depends(verifier_role(["RH", "responsable"]))
):
    return service.get_toutes_les_demandes(
        db, skip, limit
    )


# Consulter une demande
@router.get("/{conge_id}", response_model=CongeResponse)
def consulter_demande(
    conge_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(get_utilisateur_connecte)
):
    conge = service.get_demande(db, conge_id)

    if (
        utilisateur.role not in ["RH", "responsable"]
        and conge.employe_id != utilisateur.employe_id
    ):
        from fastapi import HTTPException
        raise HTTPException(
            status_code=403,
            detail="Accès interdit à cette demande"
        )

    return conge


# Accepter ou refuser une demande
@router.post(
    "/{conge_id}/decision",
    response_model=CongeResponse
)
def decider_demande(
    conge_id: int,
    donnees: CongeDecision,
    db: Session = Depends(get_db),
    utilisateur=Depends(verifier_role(["RH", "responsable"]))
):
    return service.prendre_decision(
        db, conge_id, utilisateur, donnees
    )


# Annuler sa propre demande
@router.patch(
    "/{conge_id}/annuler",
    response_model=CongeResponse
)
def annuler_demande(
    conge_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(get_utilisateur_connecte)
):
    return service.annuler_demande(
        db, conge_id, utilisateur
    )
