from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config.settings import settings


# URL de connexion MySQL
DATABASE_URL = (
    f"mysql+pymysql://{settings.DB_USER}:"
    f"{settings.DB_PASSWORD}@{settings.DB_HOST}:"
    f"{settings.DB_PORT}/{settings.DB_NAME}"
)


# Création du moteur de connexion
engine = create_engine(
    DATABASE_URL,
    echo=settings.DEBUG
)


# Création des sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Base commune à tous les modèles
Base = declarative_base()


# Dépendance FastAPI
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()