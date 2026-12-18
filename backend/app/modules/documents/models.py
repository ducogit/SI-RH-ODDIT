
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.config.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)

    nom_fichier = Column(String(255), nullable=False)
    chemin_fichier = Column(String(500), nullable=False)
    type_mime = Column(String(100), nullable=False)
    taille = Column(Integer, nullable=False)

    categorie = Column(String(100), nullable=False)


    date_creation = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )

    # Relation avec Employe
    employe = relationship(
        "Employe",
        back_populates="documents"
    )
    employe_id = Column(
    Integer,
    ForeignKey("employes.id"),
    nullable=False
)
