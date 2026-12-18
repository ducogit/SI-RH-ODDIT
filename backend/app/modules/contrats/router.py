
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.dependencies import verifier_role
from app.modules.contrats import service
from app.modules.contrats.schemas import (
    ContratCreate,
    ContratUpdate,
    ContratResponse
)

router = APIRouter(
    prefix="/contrats",
    tags=["Contrats"]
)


# ==========================================
# GESTION DES CONTRATS
# ==========================================

# 1. Afficher tous les contrats
@router.get(
    "/",
    response_model=list[ContratResponse]
)
def liste_contrats(
    db: Session = Depends(get_db),
    utilisateur=Depends(
        verifier_role([
            "administrateur",
            "RH",
            "responsable",
            "consultation"
        ])
    )
):
    return service.get_contrats(db)


# 2. Afficher un contrat par ID
@router.get(
    "/{contrat_id}",
    response_model=ContratResponse
)
def detail_contrat(
    contrat_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(
        verifier_role([
            "administrateur",
            "RH",
            "responsable",
            "consultation"
        ])
    )
):
    return service.get_contrat(db, contrat_id)


# 3. Afficher les contrats d'un employé
@router.get(
    "/employe/{employe_id}",
    response_model=list[ContratResponse]
)
def contrats_employe(
    employe_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(
        verifier_role([
            "administrateur",
            "RH",
            "responsable",
            "consultation"
        ])
    )
):
    return service.get_contrats_employe(
        db,
        employe_id
    )


# 4. Créer un contrat
@router.post(
    "/",
    response_model=ContratResponse,
    status_code=status.HTTP_201_CREATED
)
def creer_contrat(
    donnees: ContratCreate,
    db: Session = Depends(get_db),
    utilisateur=Depends(
        verifier_role([
            "administrateur",
            "RH"
        ])
    )
):
    return service.creer_contrat(db, donnees)


# 5. Modifier un contrat
@router.patch(
    "/{contrat_id}",
    response_model=ContratResponse
)
def modifier_contrat(
    contrat_id: int,
    donnees: ContratUpdate,
    db: Session = Depends(get_db),
    utilisateur=Depends(
        verifier_role([
            "administrateur",
            "RH"
        ])
    )
):
    return service.modifier_contrat(
        db,
        contrat_id,
        donnees
    )


# 6. Supprimer un contrat
@router.delete(
    "/{contrat_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def supprimer_contrat(
    contrat_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(
        verifier_role([
            "administrateur"
        ])
    )
):
    service.supprimer_contrat(db, contrat_id)

    return None
