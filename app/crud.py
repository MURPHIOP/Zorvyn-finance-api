from datetime import datetime
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas

# -----------------------------------------
# User Operations (For RBAC)
# -----------------------------------------

def get_user_by_username(db: Session, username: str) -> Optional[models.User]:
    """Fetch a user by their username to determine their role."""
    stmt = select(models.User).where(models.User.username == username)
    return db.execute(stmt).scalar_one_or_none()


# -----------------------------------------
# Transaction Operations
# -----------------------------------------

def create_transaction(db: Session, obj_in: schemas.TransactionCreate) -> models.Transaction:
    """Create a new financial transaction."""
    # Convert the Pydantic model to a dictionary and pass to the SQLAlchemy model
    db_obj = models.Transaction(**obj_in.model_dump())
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj


def get_transaction(db: Session, transaction_id: int) -> Optional[models.Transaction]:
    """Retrieve a single transaction by its ID."""
    stmt = select(models.Transaction).where(models.Transaction.id == transaction_id)
    return db.execute(stmt).scalar_one_or_none()


def get_transactions(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    type: Optional[models.TransactionType] = None,
    category: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> List[models.Transaction]:
    """
    Retrieve a list of transactions with support for pagination and dynamic filtering.
    """
    stmt = select(models.Transaction)

    # Apply dynamic filters if they are provided
    if type:
        stmt = stmt.where(models.Transaction.type == type)
    if category:
        # Case-insensitive category match
        stmt = stmt.where(models.Transaction.category.ilike(f"%{category}%"))
    if start_date:
        stmt = stmt.where(models.Transaction.date >= start_date)
    if end_date:
        stmt = stmt.where(models.Transaction.date <= end_date)

    # Apply pagination and order by most recent first
    stmt = stmt.order_by(models.Transaction.date.desc()).offset(skip).limit(limit)
    
    return list(db.execute(stmt).scalars().all())


def update_transaction(
    db: Session, db_obj: models.Transaction, obj_in: schemas.TransactionUpdate
) -> models.Transaction:
    """Update an existing transaction with new data."""
    update_data = obj_in.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(db_obj, field, value)
        
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj


def delete_transaction(db: Session, transaction_id: int) -> bool:
    """Delete a transaction by its ID."""
    db_obj = get_transaction(db, transaction_id)
    if not db_obj:
        return False
        
    db.delete(db_obj)
    db.commit()
    return True