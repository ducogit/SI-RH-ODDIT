
import pytest
from fastapi import HTTPException

from app.modules.employes.service import (
    get_employes,
    get_employe,
    creer_employe,
    modifier_employe,
    supprimer_employe,
)
from app.modules.employes.schemas import EmployeCreate, EmployeUpdate
from app.modules.employes.models import Employe

# Enregistrer les modèles liés pour SQLAlchemy
from app.modules.contrats.models import Contrat
from app.modules.utilisateur.models import Utilisateur
from app.modules.documents.models import Document


# --------------------------------------------------
# Fonction utilitaire : créer un employé de test
# --------------------------------------------------

def creer_employe_test(db_session, matricule="TEST0001"):
    donnees = EmployeCreate(
        matricule=matricule,
        nom="RAKOTO",
        prenom="Jean",
        salaire=150000,
        telephone="0340000000"
    )

    return creer_employe(db_session, donnees)


# --------------------------------------------------
# 1. CREATE : créer un employé
# --------------------------------------------------

def test_creer_employe(db_session):

    donnees = EmployeCreate(
        matricule="TEST0001",
        nom="RAKOTO",
        prenom="Jean",
        salaire=150000,
        telephone="0340000000"
    )

    employe = creer_employe(db_session, donnees)

    # Vérifier tous les champs retournés
    assert employe is not None
    assert employe.id is not None
    assert employe.matricule == "TEST0001"
    assert employe.nom == "RAKOTO"
    assert employe.prenom == "Jean"
    assert employe.salaire == 150000
    assert employe.telephone == "0340000000"

    # Vérifier que l'employé existe réellement en base
    employe_db = db_session.query(Employe).filter_by(
        matricule="TEST0001"
    ).first()

    assert employe_db is not None
    assert employe_db.nom == "RAKOTO"
    assert employe_db.prenom == "Jean"
    assert employe_db.salaire == 150000
    assert employe_db.telephone == "0340000000"


# --------------------------------------------------
# 2. READ : récupérer un employé par son ID
# --------------------------------------------------

def test_get_employe(db_session):

    employe_cree = creer_employe_test(
        db_session,
        "TEST0002"
    )

    employe = get_employe(
        db_session,
        employe_cree.id
    )

    assert employe is not None
    assert employe.id == employe_cree.id
    assert employe.matricule == "TEST0002"
    assert employe.nom == "RAKOTO"
    assert employe.prenom == "Jean"
    assert employe.salaire == 150000
    assert employe.telephone == "0340000000"


# --------------------------------------------------
# 3. READ : récupérer tous les employés
# --------------------------------------------------

def test_get_employes(db_session):

    employe_cree = creer_employe_test(
        db_session,
        "TEST0003"
    )

    employes = get_employes(db_session)

    assert employes is not None
    assert len(employes) >= 1

    employe_trouve = next(
        (e for e in employes if e.id == employe_cree.id),
        None
    )

    assert employe_trouve is not None
    assert employe_trouve.matricule == "TEST0003"


# --------------------------------------------------
# 4. UPDATE : modifier un employé
# --------------------------------------------------

def test_modifier_employe(db_session):

    employe_cree = creer_employe_test(
        db_session,
        "TEST0004"
    )

    modifications = EmployeUpdate(
        nom="RANDRIA",
        salaire=200000
    )

    employe = modifier_employe(
        db_session,
        employe_cree.id,
        modifications
    )

    # Vérifier les champs modifiés
    assert employe.nom == "RANDRIA"
    assert employe.salaire == 200000

    # Vérifier les champs non modifiés
    assert employe.matricule == "TEST0004"
    assert employe.prenom == "Jean"
    assert employe.telephone == "0340000000"

    # Vérifier les données en base
    employe_db = db_session.query(Employe).filter_by(
        id=employe_cree.id
    ).first()

    assert employe_db.nom == "RANDRIA"
    assert employe_db.salaire == 200000
    assert employe_db.matricule == "TEST0004"


# --------------------------------------------------
# 5. DELETE : supprimer un employé
# --------------------------------------------------

def test_supprimer_employe(db_session):

    employe_cree = creer_employe_test(
        db_session,
        "TEST0005"
    )

    resultat = supprimer_employe(
        db_session,
        employe_cree.id
    )

    assert resultat == {
        "message": "Employé supprimé avec succès"
    }

    # Vérifier que l'employé n'existe plus en base
    employe_db = db_session.query(Employe).filter_by(
        id=employe_cree.id
    ).first()

    assert employe_db is None


# --------------------------------------------------
# 6. ERREUR : rechercher un employé inexistant
# --------------------------------------------------

def test_get_employe_introuvable(db_session):

    with pytest.raises(HTTPException) as erreur:
        get_employe(db_session, 999999)

    assert erreur.value.status_code == 404
    assert erreur.value.detail == "Employé introuvable"


# --------------------------------------------------
# 7. ERREUR : créer un matricule déjà utilisé
# --------------------------------------------------

def test_creer_employe_matricule_existant(db_session):

    creer_employe_test(
        db_session,
        "TEST0007"
    )

    donnees = EmployeCreate(
        matricule="TEST0007",
        nom="DUPONT",
        prenom="Paul",
        salaire=180000
    )

    with pytest.raises(HTTPException) as erreur:
        creer_employe(db_session, donnees)

    assert erreur.value.status_code == 409
    assert erreur.value.detail == "Ce matricule existe déjà"

import pytest
from pydantic import ValidationError
from app.modules.employes.schemas import EmployeCreate


@pytest.mark.parametrize("donnees", [
    {"matricule": "ABC", "nom": "RAKOTO", "prenom": "Jean", "salaire": 150000},
    {"matricule": "TEST0002", "nom": "A", "prenom": "Jean", "salaire": 150000},
    {"matricule": "TEST0003", "nom": "RAKOTO", "prenom": "Jean", "salaire": 0},
    {"matricule": "TEST0004", "nom": "RAKOTO", "prenom": "Jean", "salaire": -5000},
])
def test_creation_employe_donnees_invalides(donnees):
    with pytest.raises(ValidationError):
        EmployeCreate(**donnees)
from pydantic import ValidationError
from app.modules.employes.schemas import EmployeUpdate


@pytest.mark.parametrize("donnees", [
    {"matricule": "ABC"},
    {"nom": "A"},
    {"salaire": 0},
    {"salaire": -5000},
])
def test_modification_employe_donnees_invalides(donnees):
    with pytest.raises(ValidationError):
        EmployeUpdate(**donnees)