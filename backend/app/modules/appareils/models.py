
from sqlalchemy import Column, Integer, String, DateTime, Boolean
from sqlalchemy.sql import func

from app.config.database import Base


class Appareil(Base):
    __tablename__ = "appareils"

    id = Column(Integer, primary_key=True, index=True)

    # Identifiant unique généré pour le navigateur/appareil
    identifiant = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )

    nom_appareil = Column(String(150), nullable=True)

    type_appareil = Column(String(50), nullable=True)

    systeme = Column(String(100), nullable=True)

    navigateur = Column(String(100), nullable=True)

    premiere_connexion = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )

    derniere_connexion = Column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    derniere_ip = Column(String(45), nullable=True)

    actif = Column(Boolean, default=True, nullable=False)
