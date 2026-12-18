
from contextlib import asynccontextmanager

from fastapi import FastAPI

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


@app.get("/", tags=["Accueil"])
def accueil():
    return {
        "message": "Bienvenue dans le système RH ODDIT",
        "application": settings.APP_NAME,
        "version": settings.APP_VERSION
    }
