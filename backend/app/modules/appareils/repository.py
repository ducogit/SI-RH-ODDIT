from sqlalchemy.orm import Session

from app.modules.appareils.models import Appareil


def get_by_identifiant(db: Session, identifiant: str):
    return db.query(Appareil).filter(
        Appareil.identifiant == identifiant
    ).first()


def get_by_id(db: Session, appareil_id: int):
    return db.query(Appareil).filter(
        Appareil.id == appareil_id
    ).first()


def create(db: Session, data: dict):
    appareil = Appareil(**data)
    db.add(appareil)
    db.commit()
    db.refresh(appareil)
    return appareil


def update(db: Session, appareil: Appareil, data: dict):
    for key, value in data.items():
        setattr(appareil, key, value)

    db.commit()
    db.refresh(appareil)
    return appareil


def get_all(db: Session):
    return db.query(Appareil).order_by(
        Appareil.derniere_connexion.desc()
    ).all()