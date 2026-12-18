
from sqlalchemy import (
    Column, Integer, String, Text, Boolean,
    DateTime, ForeignKey
)
from sqlalchemy.sql import func

from app.config.database import Base


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)

    utilisateur_id = Column(
        Integer,
        ForeignKey("utilisateurs.id"),
        nullable=False,
        index=True
    )

    categorie = Column(String(50), nullable=False)
    titre = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)

    lu = Column(Boolean, default=False, nullable=False)

    date_creation = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )

    date_lecture = Column(DateTime, nullable=True)

    # Identifiant unique d'un événement automatique
    cle_evenement = Column(
        String(255),
        unique=True,
        nullable=True
    )
