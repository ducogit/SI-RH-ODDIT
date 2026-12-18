
from sqlalchemy import (
    Column, Integer, String, Text, Date, DateTime, ForeignKey
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.config.database import Base


class Conge(Base):
    __tablename__ = "conges"

    id = Column(Integer, primary_key=True, index=True)

    employe_id = Column(
        Integer,
        ForeignKey("employes.id"),
        nullable=False,
        index=True
    )

    type_conge = Column(String(50), nullable=False)
    date_debut = Column(Date, nullable=False)
    date_fin = Column(Date, nullable=False)
    motif = Column(Text, nullable=False)

    statut = Column(
        String(20),
        nullable=False,
        default="en_attente",
        server_default="en_attente"
    )

    commentaire_decision = Column(Text, nullable=True)

    valide_par_id = Column(
        Integer,
        ForeignKey("utilisateurs.id"),
        nullable=True
    )

    date_decision = Column(DateTime, nullable=True)

    date_demande = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )

    employe = relationship("Employe")

    valideur = relationship(
        "Utilisateur",
        foreign_keys=[valide_par_id]
    )
