
from datetime import date, datetime
from pydantic import BaseModel, ConfigDict, Field, model_validator


class CongeCreate(BaseModel):
    type_conge: str = Field(min_length=2, max_length=50)
    date_debut: date
    date_fin: date
    motif: str = Field(min_length=3)

    @model_validator(mode="after")
    def verifier_dates(self):
        if self.date_fin < self.date_debut:
            raise ValueError(
                "La date de fin doit être après la date de début"
            )
        return self


class CongeDecision(BaseModel):
    decision: str
    commentaire_decision: str | None = None

    @model_validator(mode="after")
    def verifier_decision(self):
        if self.decision not in ["accepte", "refuse"]:
            raise ValueError(
                "La décision doit être accepte ou refuse"
            )
        return self


class CongeResponse(BaseModel):
    id: int
    employe_id: int
    type_conge: str
    date_debut: date
    date_fin: date
    motif: str
    statut: str
    commentaire_decision: str | None
    valide_par_id: int | None
    date_decision: datetime | None
    date_demande: datetime

    model_config = ConfigDict(from_attributes=True)
