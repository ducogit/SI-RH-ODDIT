
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


# 1. Tester la page d'accueil
def test_page_accueil_http():

    response = client.get("/")

    assert response.status_code == 200
    assert "Bienvenue" in response.json()["message"]


# 2. Tester la documentation Swagger
def test_documentation_swagger():

    response = client.get("/docs")

    assert response.status_code == 200

# 3. Tester le refus d'accès sans authentification
def test_liste_employes_sans_token():

    response = client.get("/employes/")

    assert response.status_code == 401

# 4. Tester l'accès aux employés avec authentification JWT
def test_liste_employes_avec_token():

    # Connexion avec un compte RH de test
    login_response = client.post(
        "/utilisateurs/login",
        data={
            "username": "user6@example.com",
            "password": "123456789"
        }
    )

    assert login_response.status_code == 200

    # Récupération du token
    token = login_response.json()["access_token"]

    # Accès aux employés avec le token
    response = client.get(
        "/employes/",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_recuperer_employe_inexistant():
    login_response = client.post(
        "/utilisateurs/login",
        data={
            "username": "user6@example.com",
            "password": "123456789"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/employes/999999",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 404