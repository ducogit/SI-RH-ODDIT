
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.core.dependencies import (
    get_utilisateur_connecte,
    verifier_role
)

from app.modules.employes import service
from app.modules.employes.schemas import (
    EmployeCreate,
    EmployeUpdate,
    EmployeResponse
)

from app.modules.appareils.dependencies import get_appareil_connecte
from app.modules.historique.service import enregistrer_action


router = APIRouter(
    prefix="/employes",
    tags=["Employés"]
)


# ==========================================
# TEST AUTHENTIFICATION
# ==========================================

@router.get("/test-auth")
def tester_authentification(
    db: Session = Depends(get_db),
    utilisateur=Depends(get_utilisateur_connecte),
    appareil=Depends(get_appareil_connecte)
):
    enregistrer_action(
        db=db,
        utilisateur_id=utilisateur.id,
        appareil_id=appareil.id,
        adresse_ip=appareil.derniere_ip,
        action="CONNEXION_TEST",
        module="AUTHENTIFICATION",
        description="Test de l'authentification"
    )

    return {
        "message": "Authentification réussie",
        "utilisateur_id": utilisateur.id,
        "email": utilisateur.email,
        "role": utilisateur.role
    }


# ==========================================
# GESTION DES EMPLOYÉS
# ==========================================

# 1. Afficher tous les employés

@router.get(
    "/",
    response_model=list[EmployeResponse]
)
def liste_employes(
    db: Session = Depends(get_db),
    utilisateur=Depends(
        verifier_role(["admin", "RH", "Employer"])
    ),
    appareil=Depends(get_appareil_connecte)
):
    employes = service.get_employes(db)

    enregistrer_action(
        db=db,
        utilisateur_id=utilisateur.id,
        appareil_id=appareil.id,
        adresse_ip=appareil.derniere_ip,
        action="CONSULTATION",
        module="EMPLOYES",
        description="Consultation de la liste des employés"
    )

    return employes


# 2. Afficher un employé par ID

@router.get(
    "/{employe_id}",
    response_model=EmployeResponse
)
def detail_employe(
    employe_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(
        verifier_role(["admin", "RH", "Employer"])
    ),
    appareil=Depends(get_appareil_connecte)
):
    employe = service.get_employe(db, employe_id)

    enregistrer_action(
        db=db,
        utilisateur_id=utilisateur.id,
        appareil_id=appareil.id,
        adresse_ip=appareil.derniere_ip,
        action="CONSULTATION",
        module="EMPLOYES",
        description=f"Consultation de l'employé ID {employe_id}"
    )

    return employe


# 3. Créer un employé

@router.post(
    "/",
    response_model=EmployeResponse,
    status_code=status.HTTP_201_CREATED
)
def creer_employe(
    donnees: EmployeCreate,
    db: Session = Depends(get_db),
    utilisateur=Depends(
        verifier_role(["admin", "RH"])
    ),
    appareil=Depends(get_appareil_connecte)
):
    employe = service.creer_employe(db, donnees)

    enregistrer_action(
        db=db,
        utilisateur_id=utilisateur.id,
        appareil_id=appareil.id,
        adresse_ip=appareil.derniere_ip,
        action="CREATION",
        module="EMPLOYES",
        description=f"Création de l'employé ID {employe.id}"
    )

    return employe


# 4. Modifier un employé

@router.patch(
    "/{employe_id}",
    response_model=EmployeResponse
)
def modifier_employe(
    employe_id: int,
    donnees: EmployeUpdate,
    db: Session = Depends(get_db),
    utilisateur=Depends(
        verifier_role(["admin", "RH"])
    ),
    appareil=Depends(get_appareil_connecte)
):
    employe = service.modifier_employe(
        db,
        employe_id,
        donnees
    )

    enregistrer_action(
        db=db,
        utilisateur_id=utilisateur.id,
        appareil_id=appareil.id,
        adresse_ip=appareil.derniere_ip,
        action="MODIFICATION",
        module="EMPLOYES",
        description=f"Modification de l'employé ID {employe_id}"
    )

    return employe


# 5. Supprimer un employé

@router.delete(
    "/{employe_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def supprimer_employe(
    employe_id: int,
    db: Session = Depends(get_db),
    utilisateur=Depends(
        verifier_role(["admin"])
    ),
    appareil=Depends(get_appareil_connecte)
):
    service.supprimer_employe(db, employe_id)

    enregistrer_action(
        db=db,
        utilisateur_id=utilisateur.id,
        appareil_id=appareil.id,
        adresse_ip=appareil.derniere_ip,
        action="SUPPRESSION",
        module="EMPLOYES",
        description=f"Suppression de l'employé ID {employe_id}"
    )

    return None
