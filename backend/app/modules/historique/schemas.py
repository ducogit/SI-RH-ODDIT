from datetime import datetime
from pydantic import BaseModel, ConfigDict


class HistoriqueBase(BaseModel):
    action: str
    module: str
    description: str
    appareil_id: int | None = None
    adresse_ip: str | None = None


class HistoriqueCreate(HistoriqueBase):
    utilisateur_id: int


class HistoriqueResponse(HistoriqueBase):
    id: int
    utilisateur_id: int
    date_action: datetime

    model_config = ConfigDict(from_attributes=True)