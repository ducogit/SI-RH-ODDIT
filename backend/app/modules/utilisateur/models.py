
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    func
)

from sqlalchemy.orm import relationship

from app.config.database import Base


class Utilisateur(Base):

    __tablename__ = "utilisateurs"

    # Identifiant unique
    id = Column(Integer, primary_key=True, index=True)

    # Employé associé au compte
    employe_id = Column(
        Integer,
        ForeignKey("employes.id"),
        unique=True,
        nullable=False
    )

    # Identifiant de connexion
    email = Column(
        String(150),
        unique=True,
        nullable=False,
        index=True
    )

    # Mot de passe haché
    mot_de_passe = Column(String(255), nullable=False)

    # Rôle de l'utilisateur
    role = Column(
        String(30),
        nullable=False,
        default="consultation"
    )

    # État du compte
    actif = Column(Boolean, nullable=False, default=True)

    # Date de création
    date_creation = Column(
        DateTime,
        nullable=False,
        server_default=func.now()
    )

    # Relation avec l'employé
    employe = relationship(
        "Employe",
        back_populates="utilisateur"
    )


class RefreshToken(Base):

    __tablename__ = "refresh_tokens"

    # Identifiant unique
    id = Column(Integer, primary_key=True, index=True)

    # Utilisateur propriétaire du token
    utilisateur_id = Column(
        Integer,
        ForeignKey("utilisateurs.id"),
        nullable=False,
        index=True
    )

    # Identifiant unique du JWT (JTI)
    jti = Column(
        String(36),
        unique=True,
        nullable=False,
        index=True
    )

    # Date d'expiration du token
    date_expiration = Column(
        DateTime,
        nullable=False
    )

    # Date de révocation (NULL = non révoqué)
    date_revocation = Column(
        DateTime,
        nullable=True
    )

    # Date de création
    date_creation = Column(
        DateTime,
        nullable=False,
        server_default=func.now()
    )
