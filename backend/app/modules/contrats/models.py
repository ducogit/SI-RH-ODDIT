
from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    Date,
    DateTime,
    func
)
from sqlalchemy.orm import relationship

from app.config.database import Base


class Contrat(Base):

    __tablename__ = "contrats"

    id = Column(Integer, primary_key=True, index=True)

    type_contrat = Column(String(50), nullable=False)

    salaire = Column(Integer, nullable=False)

    date_debut = Column(Date, nullable=False)

    date_fin = Column(Date, nullable=True)

    employe_id = Column(
        Integer,
        ForeignKey("employes.id"),
        nullable=False
    )

    # =====================================
    # DOCUMENT PDF DU CONTRAT
    # =====================================

    nom_fichier = Column(String(255), nullable=True)

    nom_stockage = Column(String(255), unique=True, nullable=True)

    chemin_fichier = Column(String(500), nullable=True)

    taille_fichier = Column(Integer, nullable=True)

    date_ajout_document = Column(
        DateTime,
        nullable=True
    )

    # Utilisateur ayant déposé le contrat
    utilisateur_id = Column(
        Integer,
        ForeignKey("utilisateurs.id"),
        nullable=True
    )

    # Relation avec l'employé
    employe = relationship(
        "Employe",
        back_populates="contrats"
    )

    # Relation avec l'utilisateur déposant
    utilisateur = relationship(
        "Utilisateur"
    )
