from fastapi import Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session

from app.config.database import get_db
from app.modules.appareils.service import obtenir_appareil


def get_appareil_connecte(
    request: Request,
    response: Response,
    db: Session = Depends(get_db)
):
    appareil = obtenir_appareil(db, request, response)

    if not appareil.actif:
        raise HTTPException(
            status_code=403,
            detail="Cet appareil a été révoqué. Contactez l'administrateur."
        )

    return appareil