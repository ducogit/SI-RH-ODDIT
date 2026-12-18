
from pydantic import BaseModel, Field, EmailStr, ConfigDict


# Création d'un utilisateur
class UtilisateurCreate(BaseModel):

    employe_id: int
    email: EmailStr
    mot_de_passe: str = Field(min_length=8)
    role: str = "consultation"


# Modification partielle
class UtilisateurUpdate(BaseModel):

    email: EmailStr | None = None
    mot_de_passe: str | None = Field(default=None, min_length=8)
    role: str | None = None
    actif: bool | None = None


# Réponse de l'API
class UtilisateurResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int
    employe_id: int
    email: EmailStr
    role: str
    actif: bool
    
# 4. Connexion d'un utilisateur
class UtilisateurLogin(BaseModel):
    email: EmailStr
    mot_de_passe: str = Field(min_length=8)