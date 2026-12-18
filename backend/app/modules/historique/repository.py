from sqlalchemy.orm import Session

from app.modules.historique.models import Historique
from app.modules.utilisateur.models import Utilisateur


def create(db: Session, historique_data: dict):
    historique = Historique(**historique_data)
    db.add(historique)
    db.flush()
    return historique


def get_by_id(db: Session, historique_id: int):
    return db.query(Historique).filter(
        Historique.id == historique_id
    ).first()


def get_all(db: Session, skip: int = 0, limit: int = 10):
    return db.query(Historique).order_by(
        Historique.date_action.desc()
    ).offset(skip).limit(limit).all()


def get_by_utilisateur(
    db: Session,
    utilisateur_id: int,
    skip: int = 0,
    limit: int = 10
):
    return db.query(Historique).filter(
        Historique.utilisateur_id == utilisateur_id
    ).order_by(
        Historique.date_action.desc()
    ).offset(skip).limit(limit).all()


def get_by_employe(
    db: Session,
    employe_id: int,
    skip: int = 0,
    limit: int = 10
):
    return (
        db.query(Historique)
        .join(
            Utilisateur,
            Historique.utilisateur_id == Utilisateur.id
        )
        .filter(Utilisateur.employe_id == employe_id)
        .order_by(Historique.date_action.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )