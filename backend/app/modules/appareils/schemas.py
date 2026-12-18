from datetime import datetime
from pydantic import BaseModel, ConfigDict


class AppareilBase(BaseModel):
    nom_appareil: str | None = None
    type_appareil: str | None = None
    systeme: str | None = None
    navigateur: str | None = None


class AppareilCreate(AppareilBase):
    identifiant: str


class AppareilResponse(AppareilBase):
    id: int
    premiere_connexion: datetime
    derniere_connexion: datetime
    derniere_ip: str | None = None
    actif: bool

    model_config = ConfigDict(from_attributes=True)