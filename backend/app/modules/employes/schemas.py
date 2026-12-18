from pydantic import BaseModel, Field, ConfigDict


# Création d'un employé
class EmployeCreate(BaseModel):

    matricule: str = Field(min_length=6, max_length=20)
    nom: str = Field(min_length=2, max_length=100)
    prenom: str = Field(min_length=2, max_length=100)
    salaire: float = Field(gt=0)
    telephone: str | None = None


# Modification partielle
class EmployeUpdate(BaseModel):

    matricule: str | None = Field(default=None, min_length=6, max_length=20)
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    salaire: float | None = Field(default=None, gt=0)
    telephone: str | None = None


# Réponse de l'API
class EmployeResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    matricule: str
    nom: str
    prenom: str
    salaire: float
    telephone: str | None = None