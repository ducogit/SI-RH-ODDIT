import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR))


import pytest

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker
from app.config.settings import settings


# Connexion réservée à la base de test
TEST_DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=settings.DB_USER,
    password=settings.DB_PASSWORD,
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    database="RH_FAST_TEST",
)

test_engine = create_engine(
    TEST_DATABASE_URL,
    echo=False
)


@pytest.fixture
def db_session():
    # Ouvrir une connexion
    connection = test_engine.connect()

    # Vérifier qu'on utilise bien la base de test
    database_name = connection.execute(
        text("SELECT DATABASE()")
    ).scalar()

    if database_name.lower() != "rh_fast_test":
        connection.close()
        raise RuntimeError(
            f"Base incorrecte : {database_name}"
        )

    # Démarrer une transaction
    transaction = connection.get_transaction()

    TestSession = sessionmaker(
        bind=connection,
        autoflush=False,
        autocommit=False,
        join_transaction_mode="create_savepoint"
    )

    db = TestSession()

    try:
        yield db
    finally:
        db.close()
        transaction.rollback()
        connection.close()
