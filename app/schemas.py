from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict, EmailStr

from app.models import TransactionType, UserRole

# -----------------------------------------
# User Schemas (For basic RBAC demonstration)
# -----------------------------------------

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr

class UserResponse(UserBase):
    id: int
    role: UserRole

    model_config = ConfigDict(from_attributes=True)


# -----------------------------------------
# Transaction Schemas
# -----------------------------------------

class TransactionBase(BaseModel):
    amount: float = Field(..., gt=0, description="Transaction amount must be strictly greater than zero.")
    type: TransactionType = Field(..., description="Must be either 'income' or 'expense'.")
    category: str = Field(..., min_length=1, max_length=50, description="Category of the transaction.")
    notes: Optional[str] = Field(None, max_length=500, description="Optional notes or description.")

class TransactionCreate(TransactionBase):
    """Schema for creating a new transaction."""
    pass

class TransactionUpdate(BaseModel):
    """Schema for updating an existing transaction. All fields are optional."""
    amount: Optional[float] = Field(None, gt=0)
    type: Optional[TransactionType] = None
    category: Optional[str] = Field(None, min_length=1, max_length=50)
    notes: Optional[str] = Field(None, max_length=500)

class TransactionResponse(TransactionBase):
    """Schema for returning transaction data, including DB-generated fields."""
    id: int
    date: datetime

    # ConfigDict(from_attributes=True) allows Pydantic to read data from SQLAlchemy ORM models
    model_config = ConfigDict(from_attributes=True)


# -----------------------------------------
# Analytics & Summary Schemas
# -----------------------------------------

class CategoryBreakdown(BaseModel):
    category: str
    total: float

class AnalyticsSummaryResponse(BaseModel):
    """Schema for the main financial summary dashboard."""
    total_income: float
    total_expenses: float
    current_balance: float
    category_breakdown: List[CategoryBreakdown]
    recent_transactions: List[TransactionResponse]