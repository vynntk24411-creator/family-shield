
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.supabase import (
    create_auth_client,
    create_admin_client
)

security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"}
        )

    token = credentials.credentials

    try:
        client = create_auth_client()
        response = client.auth.get_user(token)
        user = response.user

        if user is None:
            raise ValueError("Invalid user")

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"}
        )

    try:
        admin = create_admin_client()

        profile = (
            admin.table("users")
            .select("user_id, display_name")
            .eq("user_id", str(user.id))
            .limit(1)
            .execute()
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    if not profile.data:
        raise HTTPException(
            status_code=403,
            detail="User profile not found"
        )

    return {
        "user_id": str(user.id),
        "email": user.email or "",
        "display_name": profile.data[0]["display_name"]
    }
