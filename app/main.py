import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from dotenv import load_dotenv

from app.database import engine
from app import models
from app.api.endpoints import transactions, analytics

# Load environment variables from .env file
load_dotenv()

PROJECT_NAME = os.getenv("PROJECT_NAME", "Zorvyn Finance API")
VERSION = os.getenv("VERSION", "1.0.0")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize the database tables on application startup.
    # In a production environment, you would typically use Alembic for migrations,
    # but create_all is perfect for this assignment's SQLite setup.
    models.Base.metadata.create_all(bind=engine)
    yield
    # Any necessary cleanup logic would go here

app = FastAPI(
    title=PROJECT_NAME,
    version=VERSION,
    lifespan=lifespan,
    description="Python-based Finance System Backend for Internship Assignment"
)

# Register the functional routers
app.include_router(transactions.router, prefix="/api/transactions", tags=["Transactions"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])

@app.get("/", tags=["Health Check"])
def health_check():
    """
    Root endpoint to verify the API is up and running.
    """
    return {
        "status": "online",
        "project": PROJECT_NAME,
        "version": VERSION,
        "message": "The backend system is operational."
    }