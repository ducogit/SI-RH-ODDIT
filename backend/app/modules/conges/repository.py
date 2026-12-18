
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.modules.conges.models import Conge


def create(db: Session, donnees: dict):
    conge = Conge(**donnees)
    db.add(conge)
    db.flush()
    return conge


def get_by_id(db: Session, conge_id: int):
    return db.query(Conge).filter(
        Conge.id == conge_id
    ).first()


def get_by_employe(
    db: Session,
    employe_id: int,
    skip: int = 0,
    limit: int = 20
):
    return (
        db.query(Conge)
        .filter(Conge.employe_id == employe_id)
        .order_by(Conge.date_demande.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_all(db: Session, skip: int = 0, limit: int = 20):
    return (
        db.query(Conge)
        .order_by(Conge.date_demande.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def existe_chevauchement(
    db: Session,
    employe_id: int,
    date_debut,
    date_fin
):
    return (
        db.query(Conge)
        .filter(
            Conge.employe_id == employe_id,
            Conge.statut.in_(["en_attente", "accepte"]),
            Conge.date_debut <= date_fin,
            Conge.date_fin >= date_debut
        )
        .first()
    )


def update(db: Session, conge: Conge, modifications: dict):
    for champ, valeur in modifications.items():
        setattr(conge, champ, valeur)

    db.flush()
    return conge
