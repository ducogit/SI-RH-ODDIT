
from sqlalchemy import (
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    Text
)
from sqlalchemy.sql import func

from app.config.database import Base


class Historique(Base):
    __tablename__ = "historiques"

    id = Column(Integer, primary_key=True, index=True)

    utilisateur_id = Column(
        Integer,
        ForeignKey("utilisateurs.id"),
        nullable=False
    )

    appareil_id = Column(
        Integer,
        ForeignKey("appareils.id"),
        nullable=True
    )

    action = Column(String(100), nullable=False)

    module = Column(String(100), nullable=False)

    description = Column(Text, nullable=False)

    adresse_ip = Column(String(45), nullable=True)

    date_action = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )
