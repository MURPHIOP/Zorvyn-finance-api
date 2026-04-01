import os
from fastapi import Header, HTTPException, status, Depends
from sqlalchemy.orm import Session

# Re-export get_db so all endpoints can import dependencies from a single location
from app.database import get_db
from app.models import UserRole

# Retrieve the custom header name from environment variables
ROLE_HEADER = os.getenv("ROLE_HEADER_NAME", "X-User-Role")

def get_current_user_role(
    x_user_role: str = Header(
        default=UserRole.VIEWER.value,
        alias=ROLE_HEADER,
        description="Simulated role for RBAC: Viewer, Analyst, Admin"
    )
) -> UserRole:
    """
    Extracts and validates the user role from the request header.
    Acts as a lightweight authentication mechanism for the assignment evaluation.
    """
    try:
        # Validate that the header string matches one of our defined Enum roles
        return UserRole(x_user_role)
    except ValueError:
        valid_roles = [r.value for r in UserRole]
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Invalid role provided. Allowed values are: {valid_roles}"
        )

def verify_analyst_access(role: UserRole = Depends(get_current_user_role)) -> UserRole:
    """Gatekeeper dependency: Requires Analyst or Admin permissions."""
    if role not in [UserRole.ANALYST, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Analyst or Admin role required."
        )
    return role

def verify_admin_access(role: UserRole = Depends(get_current_user_role)) -> UserRole:
    """Gatekeeper dependency: Requires strict Admin permissions."""
    if role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied. Strict Admin role required to modify records."
        )
    return role