
from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime


# Schéma pour l'importation d'un document
class DocumentCreate(BaseModel):
    categorie: str = Field(min_length=2, max_length=100)


# Schéma pour afficher un document
class DocumentResponse(BaseModel):
    id: int
    nom_fichier: str
    type_mime: str
    taille: int
    categorie: str
    employe_id: int
    date_creation: datetime

    model_config = ConfigDict(from_attributes=True)
