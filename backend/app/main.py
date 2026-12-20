
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from app.config.settings import settings
from app.routers import api_router

# Import des modèles pour Alembic
from app.modules.documents.models import Document
from app.modules.conges.models import Conge
from app.modules.notifications.models import Notification

from app.modules.notifications.scheduler import (
    demarrer_scheduler,
    arreter_scheduler
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    demarrer_scheduler()
    yield
    arreter_scheduler()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan
)

app.include_router(api_router)


@app.get("/", response_class=HTMLResponse, tags=["Accueil"])
def accueil():

    html = """
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>SI-RH ODDIT</title>

        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }

            body {
                font-family: Arial, sans-serif;
                background: #f4f7fb;
                color: #263445;
            }

            header {
                background: #ffffff;
                padding: 18px 7%;
                display: flex;
                justify-content: space-between;
                align-items: center;
                box-shadow: 0 2px 10px rgba(0,0,0,0.06);
                flex-wrap: wrap;
                gap: 15px;
            }

            .logo {
                font-size: 25px;
                font-weight: bold;
                color: #0086c9;
            }

            .logo span {
                color: #263445;
            }

            nav {
                display: flex;
                gap: 25px;
                flex-wrap: wrap;
            }

            nav a {
                text-decoration: none;
                color: #34495e;
                font-weight: 600;
                font-size: 14px;
            }

            nav a:hover {
                color: #0086c9;
            }

            .hero {
                background: linear-gradient(135deg, #006da8, #00a2e8);
                color: white;
                padding: 90px 7%;
                text-align: center;
            }

            .hero h1 {
                font-size: 38px;
                margin-bottom: 20px;
            }

            .hero p {
                font-size: 17px;
                line-height: 1.7;
                max-width: 700px;
                margin: auto;
            }

            .buttons {
                margin-top: 30px;
                display: flex;
                justify-content: center;
                gap: 15px;
                flex-wrap: wrap;
            }

            .btn {
                display: inline-block;
                padding: 13px 25px;
                border-radius: 6px;
                text-decoration: none;
                font-weight: bold;
            }

            .btn-primary {
                background: white;
                color: #007db8;
            }

            .btn-secondary {
                border: 1px solid white;
                color: white;
            }

            .section {
                padding: 55px 7%;
                text-align: center;
            }

            .section h2 {
                margin-bottom: 15px;
                color: #263445;
            }

            .cards {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
                gap: 22px;
                margin-top: 35px;
            }

            .card {
                background: white;
                padding: 28px 20px;
                border-radius: 10px;
                box-shadow: 0 3px 15px rgba(0,0,0,0.05);
            }

            .card h3 {
                color: #0086c9;
                margin-bottom: 12px;
            }

            .card p {
                color: #667788;
                line-height: 1.6;
                font-size: 14px;
            }

            footer {
                background: #263445;
                color: white;
                text-align: center;
                padding: 22px;
                font-size: 13px;
            }

            @media (max-width: 600px) {
                header {
                    justify-content: center;
                }

                nav {
                    justify-content: center;
                    gap: 15px;
                }

                .hero {
                    padding: 65px 6%;
                }

                .hero h1 {
                    font-size: 29px;
                }
            }
        </style>
    </head>

    <body>

        <header>
            <div class="logo">ODDIT <span>| SI-RH</span></div>

            <nav>
                <a href="/">Accueil</a>
                <a href="#apropos">À propos</a>
                <a href="#services">Services</a>
                <a href="/docs">Documentation API</a>
                <a href="/redoc">ReDoc</a>
            </nav>
        </header>

        <section class="hero">
            <h1>Bienvenue dans SI-RH ODDIT</h1>

            <p>
                Système intégré de gestion des ressources humaines.
                Une plateforme destinée à faciliter la gestion,
                le suivi et la centralisation des informations
                relatives au personnel.
            </p>

            <div class="buttons">
                <a href="/docs" class="btn btn-primary">
                    Explorer l'API
                </a>

                <a href="#services" class="btn btn-secondary">
                    Découvrir les services
                </a>
            </div>
        </section>

        <section class="section" id="apropos">
            <h2>À propos de la plateforme</h2>
            <p>
                SI-RH ODDIT accompagne la modernisation
                de la gestion des ressources humaines.
            </p>
        </section>

        <section class="section" id="services">
            <h2>Nos fonctionnalités</h2>

            <div class="cards">

                <div class="card">
                    <h3>Gestion des employés</h3>
                    <p>Centralisation et suivi des dossiers du personnel.</p>
                </div>

                <div class="card">
                    <h3>Gestion des contrats</h3>
                    <p>Suivi des contrats et de leurs échéances.</p>
                </div>

                <div class="card">
                    <h3>Gestion des congés</h3>
                    <p>Demandes, validation et suivi des congés.</p>
                </div>

                <div class="card">
                    <h3>Gestion documentaire</h3>
                    <p>Stockage et consultation des documents RH.</p>
                </div>

            </div>
        </section>

        <footer>
            SI-RH ODDIT — Système de gestion des ressources humaines
            <br><br>
            Version : __VERSION__
        </footer>

    </body>
    </html>
    """

    return html.replace("__VERSION__", settings.APP_VERSION)
