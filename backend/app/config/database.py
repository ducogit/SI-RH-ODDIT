
import os

from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker, declarative_base

from app.config.settings import settings


# Type de base : mysql en local, postgres sur Render
DB_TYPE = os.getenv("DB_TYPE", "mysql").lower()

if DB_TYPE == "postgres":
    DATABASE_URL = URL.create(
        drivername="postgresql+psycopg2",
        username=settings.DB_USER,
        password=settings.DB_PASSWORD,
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        database=settings.DB_NAME,
    )

elif DB_TYPE == "mysql":
    DATABASE_URL = URL.create(
        drivername="mysql+pymysql",
        username=settings.DB_USER,
        password=settings.DB_PASSWORD,
        host=settings.DB_HOST,
        port=settings.DB_PORT,
        database=settings.DB_NAME,
    )

else:
    raise ValueError(f"Type de base de données inconnu : {DB_TYPE}")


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
