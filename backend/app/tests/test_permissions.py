
import pytest
from types import SimpleNamespace
from fastapi import HTTPException

from app.core.dependencies import verifier_role


@pytest.mark.parametrize(
    "role, roles_autorises",
    [
        ("admin", ["admin", "RH"]),
        ("RH", ["admin", "RH"]),
        ("Employer", ["admin", "RH", "Employer"]),
        ("administrateur", ["administrateur", "RH"]),
        ("responsable", ["administrateur", "RH", "responsable"]),
        ("consultation", ["administrateur", "RH", "responsable", "consultation"]),
    ],
)
def test_role_autorise(role, roles_autorises):
    utilisateur = SimpleNamespace(role=role)

    verification = verifier_role(roles_autorises)

    resultat = verification(utilisateur=utilisateur)

    assert resultat == utilisateur


@pytest.mark.parametrize(
    "role, roles_autorises",
    [
        ("Employer", ["admin", "RH"]),
        ("consultation", ["admin", "RH"]),
        ("responsable", ["admin", "RH"]),
        ("admin", ["administrateur", "RH"]),
        ("Employer", ["administrateur", "RH"]),
        ("RH", ["admin"]),
    ],
)
def test_role_refuse(role, roles_autorises):
    utilisateur = SimpleNamespace(role=role)

    verification = verifier_role(roles_autorises)

    with pytest.raises(HTTPException) as erreur:
        verification(utilisateur=utilisateur)

    assert erreur.value.status_code == 403
    assert erreur.value.detail == "Vous n'avez pas les permissions nécessaires"
