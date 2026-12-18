from fastapi import HTTPException
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.modules.historique import repository


def enregistrer_action(
    db: Session,
    utilisateur_id: int,
    action: str,
    module: str,
    description: str,
    appareil_id: int | None = None,
    adresse_ip: str | None = None
):
    historique_data = {
        "utilisateur_id": utilisateur_id,
        "appareil_id": appareil_id,
        "adresse_ip": adresse_ip,
        "action": action,
        "module": module,
        "description": description
    }

    try:
        historique = repository.create(db, historique_data)
        db.commit()
        db.refresh(historique)
        return historique

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Impossible d'enregistrer l'action dans l'historique"
        )


def get_historique(db: Session, historique_id: int):
    historique = repository.get_by_id(db, historique_id)

    if not historique:
        raise HTTPException(
            status_code=404,
            detail="Historique introuvable"
        )

    return historique


def _valider_pagination(page: int, limit: int):
    if page < 1:
        raise HTTPException(
            status_code=400,
            detail="La page doit être supérieure ou égale à 1"
        )

    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=400,
            detail="La limite doit être comprise entre 1 et 100"
        )


def get_tous_les_historiques(
    db: Session,
    page: int = 1,
    limit: int = 10
):
    _valider_pagination(page, limit)

    return repository.get_all(
        db,
        skip=(page - 1) * limit,
        limit=limit
    )


def get_historique_utilisateur(
    db: Session,
    utilisateur_id: int,
    page: int = 1,
    limit: int = 10
):
    _valider_pagination(page, limit)

    return repository.get_by_utilisateur(
        db,
        utilisateur_id,
        skip=(page - 1) * limit,
        limit=limit
    )


def get_historique_employe(
    db: Session,
    employe_id: int,
    page: int = 1,
    limit: int = 10
):
    _valider_pagination(page, limit)

    return repository.get_by_employe(
        db,
        employe_id,
        skip=(page - 1) * limit,
        limit=limit
    )