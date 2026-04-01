from typing import List, Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app import crud, schemas, models
from app.api import deps

router = APIRouter()

@router.post("/", response_model=schemas.TransactionResponse, status_code=status.HTTP_201_CREATED)
def create_transaction(
    transaction_in: schemas.TransactionCreate,
    db: Session = Depends(deps.get_db),
    # RBAC: Only Admins can create new records
    _role: models.UserRole = Depends(deps.verify_admin_access),
):
    """
    Create a new financial record.
    **Access Level**: Admin only.
    """
    return crud.create_transaction(db=db, obj_in=transaction_in)


@router.get("/", response_model=List[schemas.TransactionResponse])
def read_transactions(
    skip: int = Query(0, ge=0, description="Pagination offset"),
    limit: int = Query(100, ge=1, le=1000, description="Pagination limit"),
    type: Optional[models.TransactionType] = Query(None, description="Filter by 'income' or 'expense'"),
    category: Optional[str] = Query(None, description="Filter by category (case-insensitive)"),
    start_date: Optional[datetime] = Query(None, description="Filter records from this date"),
    end_date: Optional[datetime] = Query(None, description="Filter records up to this date"),
    db: Session = Depends(deps.get_db),
    # RBAC: Viewers, Analysts, and Admins can all list and filter records
    _role: models.UserRole = Depends(deps.get_current_user_role),
):
    """
    Retrieve a list of financial records. 
    Supports pagination and dynamic filtering by type, category, and date range.
    **Access Level**: Viewer, Analyst, Admin.
    """
    transactions = crud.get_transactions(
        db=db,
        skip=skip,
        limit=limit,
        type=type,
        category=category,
        start_date=start_date,
        end_date=end_date,
    )
    return transactions


@router.get("/{transaction_id}", response_model=schemas.TransactionResponse)
def read_transaction(
    transaction_id: int,
    db: Session = Depends(deps.get_db),
    _role: models.UserRole = Depends(deps.get_current_user_role),
):
    """
    Retrieve a specific financial record by its unique ID.
    **Access Level**: Viewer, Analyst, Admin.
    """
    transaction = crud.get_transaction(db=db, transaction_id=transaction_id)
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found."
        )
    return transaction


@router.put("/{transaction_id}", response_model=schemas.TransactionResponse)
def update_transaction(
    transaction_id: int,
    transaction_in: schemas.TransactionUpdate,
    db: Session = Depends(deps.get_db),
    # RBAC: Only Admins can update records
    _role: models.UserRole = Depends(deps.verify_admin_access),
):
    """
    Update a specific financial record. 
    You only need to send the fields you wish to modify.
    **Access Level**: Admin only.
    """
    transaction = crud.get_transaction(db=db, transaction_id=transaction_id)
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found."
        )
    return crud.update_transaction(db=db, db_obj=transaction, obj_in=transaction_in)


@router.delete("/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(
    transaction_id: int,
    db: Session = Depends(deps.get_db),
    # RBAC: Only Admins can delete records
    _role: models.UserRole = Depends(deps.verify_admin_access),
):
    """
    Delete a specific financial record.
    **Access Level**: Admin only.
    """
    success = crud.delete_transaction(db=db, transaction_id=transaction_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found."
        )
    # 204 No Content requires returning None or no body
    return None