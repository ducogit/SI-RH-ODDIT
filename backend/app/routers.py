
from fastapi import APIRouter

from app.modules.employes.router import router as employes_router
from app.modules.contrats.router import router as contrats_router
from app.modules.utilisateur.router import router as utilisateur_router
from app.modules.documents.router import router as documents_router
from app.modules.historique.router import router as historique_router
from app.modules.appareils.router import router as appareils_router
from app.modules.conges.router import router as conges_router
from app.modules.notifications.router import router as notifications_router
# Routeur principal
api_router = APIRouter()


# Enregistrement des sous-routeurs
api_router.include_router(employes_router)
api_router.include_router(contrats_router)
api_router.include_router(utilisateur_router)
api_router.include_router(documents_router)
api_router.include_router(historique_router)
api_router.include_router(appareils_router)
api_router.include_router(conges_router)
api_router.include_router(notifications_router)