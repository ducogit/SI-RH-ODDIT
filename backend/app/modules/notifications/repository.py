
from sqlalchemy.orm import Session

from app.modules.notifications.models import Notification
from app.modules.utilisateur.models import Utilisateur


def create(db: Session, donnees: dict):
    notification = Notification(**donnees)
    db.add(notification)
    db.flush()
    return notification


def get_by_id(db: Session, notification_id: int):
    return db.query(Notification).filter(
        Notification.id == notification_id
    ).first()


def get_by_event_key(db: Session, cle_evenement: str):
    return db.query(Notification).filter(
        Notification.cle_evenement == cle_evenement
    ).first()


def get_by_utilisateur(
    db: Session,
    utilisateur_id: int,
    skip: int = 0,
    limit: int = 20
):
    return (
        db.query(Notification)
        .filter(Notification.utilisateur_id == utilisateur_id)
        .order_by(Notification.date_creation.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def count_non_lues(db: Session, utilisateur_id: int):
    return db.query(Notification).filter(
        Notification.utilisateur_id == utilisateur_id,
        Notification.lu.is_(False)
    ).count()


def get_utilisateurs_par_roles(db: Session, roles: list[str]):
    return db.query(Utilisateur).filter(
        Utilisateur.role.in_(roles),
        Utilisateur.actif.is_(True)
    ).all()


def get_utilisateur(db: Session, utilisateur_id: int):
    return db.query(Utilisateur).filter(
        Utilisateur.id == utilisateur_id,
        Utilisateur.actif.is_(True)
    ).first()


def update(db: Session, notification: Notification, modifications: dict):
    for champ, valeur in modifications.items():
        setattr(notification, champ, valeur)

    db.flush()
    return notification


def marquer_toutes_lues(db: Session, utilisateur_id: int):
    db.query(Notification).filter(
        Notification.utilisateur_id == utilisateur_id,
        Notification.lu.is_(False)
    ).update(
        {"lu": True},
        synchronize_session=False
    )
