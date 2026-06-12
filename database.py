# database.py - Duomenų bazės konfigūracija

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

# SQLite failas bus sukurtas automatiškai
DATABASE_URL = "sqlite:///./rezervacijos.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # Būtina SQLite + FastAPI
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """Priklausomybė (dependency) - gauti DB sesiją kiekvienam request'ui"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
