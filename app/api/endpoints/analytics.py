from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app import schemas, models
from app.api import deps

router = APIRouter()

@router.get("/summary", response_model=schemas.AnalyticsSummaryResponse)
def get_analytics_summary(
    db: Session = Depends(deps.get_db),
    # RBAC: Viewers, Analysts, and Admins can all view the main dashboard
    _role: models.UserRole = Depends(deps.get_current_user_role),
):
    """
    Generate a comprehensive financial summary dashboard.
    Calculates total income, total expenses, current balance, category breakdown, 
    and fetches recent transactions in a single optimized request.
    **Access Level**: Viewer, Analyst, Admin.
    """
    
    # 1. Calculate Total Income
    # We use coalesce to return 0.0 instead of None if there are no records
    income_stmt = select(func.coalesce(func.sum(models.Transaction.amount), 0.0)).where(
        models.Transaction.type == models.TransactionType.INCOME
    )
    total_income = db.execute(income_stmt).scalar_one()

    # 2. Calculate Total Expenses
    expense_stmt = select(func.coalesce(func.sum(models.Transaction.amount), 0.0)).where(
        models.Transaction.type == models.TransactionType.EXPENSE
    )
    total_expenses = db.execute(expense_stmt).scalar_one()

    # 3. Calculate Current Balance
    current_balance = total_income - total_expenses

    # 4. Calculate Category Breakdown
    # Groups transactions by category and sums the amounts
    cat_stmt = (
        select(
            models.Transaction.category,
            func.sum(models.Transaction.amount).label("total")
        )
        .group_by(models.Transaction.category)
        .order_by(func.sum(models.Transaction.amount).desc())
    )
    cat_results = db.execute(cat_stmt).all()
    
    category_breakdown = [
        schemas.CategoryBreakdown(category=row.category, total=row.total)
        for row in cat_results
    ]

    # 5. Fetch Recent Activity (Last 5 transactions)
    recent_stmt = select(models.Transaction).order_by(models.Transaction.date.desc()).limit(5)
    recent_transactions = db.execute(recent_stmt).scalars().all()

    return schemas.AnalyticsSummaryResponse(
        total_income=total_income,
        total_expenses=total_expenses,
        current_balance=current_balance,
        category_breakdown=category_breakdown,
        recent_transactions=list(recent_transactions)
    )