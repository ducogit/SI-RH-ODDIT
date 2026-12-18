
from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class NotificationResponse(BaseModel):
    id: int
    utilisateur_id: int
    categorie: str
    titre: str
    message: str
    lu: bool
    date_creation: datetime
    date_lecture: datetime | None

    model_config = ConfigDict(from_attributes=True)


class NotificationAdministrativeCreate(BaseModel):
    titre: str = Field(min_length=3, max_length=200)
    message: str = Field(min_length=3)
    destinataire_id: int | None = None
    destinataire_role: str | None = None
