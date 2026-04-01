import enum
from datetime import datetime
from typing import Optional

from sqlalchemy import String, Float, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.database import Base


class TransactionType(str, enum.Enum):
    """Enum for restricting transaction types."""
    INCOME = "income"
    EXPENSE = "expense"


class UserRole(str, enum.Enum):
    """Enum for user roles to handle authorization levels."""
    VIEWER = "Viewer"
    ANALYST = "Analyst"
    ADMIN = "Admin"


class User(Base):
    """
    Represents a system user. 
    Used primarily to demonstrate role-based access control (RBAC).
    """
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    email: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    
    # We store the Enum as a String in the database for better SQLite compatibility
    role: Mapped[UserRole] = mapped_column(String(20), default=UserRole.VIEWER, nullable=False)


class Transaction(Base):
    """
    Represents a single financial ledger entry (income or expense).
    """
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    
    type: Mapped[TransactionType] = mapped_column(String(20), index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    
    # Automatically records the timestamp when the entry is created
    date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )
    
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)