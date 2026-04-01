import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# Retrieve the database URL from environment variables, defaulting to a local SQLite file
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./finance.db")

# create_engine sets up the connection pool and dialect details.
# connect_args={"check_same_thread": False} is strictly required for SQLite with FastAPI,
# as FastAPI might handle a single request across multiple threads.
engine = create_engine(
    DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

# SessionLocal is a factory for generating new database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for our SQLAlchemy ORM models (SQLAlchemy 2.0 style)
class Base(DeclarativeBase):
    pass

def get_db():
    """
    FastAPI dependency that provides a database session per request.
    Yields the session and ensures it is safely closed after the request finishes,
    preventing database connection leaks.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()