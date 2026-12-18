
from sqlalchemy import Column, Date, ForeignKey, Integer, String, Float
from sqlalchemy.orm import relationship

from app.config.database import Base


class Employe(Base):

    __tablename__ = "employes"

    id = Column(Integer, primary_key=True, index=True)

    matricule = Column(String(20), unique=True, nullable=False)

    nom = Column(String(100), nullable=False)

    prenom = Column(String(100), nullable=False)

    salaire = Column(Float, nullable=False)

    telephone = Column(String(20), nullable=True)
    
    date_archivage = Column(Date, nullable=True, default=None)
    # Relation avec les contrats
    contrats = relationship(
        "Contrat",
        back_populates="employe"
    )

    # Relation avec l'utilisateur
    utilisateur = relationship(
        "Utilisateur",
        back_populates="employe"
    )
    
    documents = relationship(
    "Document",
    back_populates="employe",
)
    