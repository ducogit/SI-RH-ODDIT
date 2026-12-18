from datetime import date
from pydantic import BaseModel, Field, ConfigDict


# Création d'un contrat
class ContratCreate(BaseModel):

    type_contrat: str = Field(min_length=2, max_length=50)
    salaire: int = Field(gt=0)
    date_debut: date
    date_fin: date | None = None
    employe_id: int = Field(gt=0)


# Modification partielle
class ContratUpdate(BaseModel):

    type_contrat: str | None = Field(default=None, min_length=2, max_length=50)
    salaire: int | None = Field(default=None, gt=0)
    date_debut: date | None = None
    date_fin: date | None = None


# Réponse de l'API
class ContratResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    type_contrat: str
    salaire: int
    date_debut: date
    date_fin: date | None = None
    employe_id: int