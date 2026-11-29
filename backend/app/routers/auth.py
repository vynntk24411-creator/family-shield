
from fastapi import APIRouter, Depends, HTTPException
from supabase_auth.errors import AuthApiError

from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    UserResponse
)

from app.core.supabase import (
    create_auth_client,
    create_admin_client
)

from app.core.security import get_current_user


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest):

    client = create_auth_client()

    try:
        response = client.auth.sign_in_with_password({
            "email": payload.email.strip(),
            "password": payload.password
        })

    except AuthApiError as error:
        if error.status == 429:
            raise HTTPException(
                status_code=429,
                detail="Too many login attempts"
            )

        if error.status in (400, 401, 403, 422):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password"
            )

        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable"
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable"
        )

    if not response.user or not response.session:
        raise HTTPException(
            status_code=401,
            detail="Login failed"
        )

    user = response.user
    session = response.session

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

    return LoginResponse(
        access_token=session.access_token,
        refresh_token=session.refresh_token,
        expires_in=session.expires_in,
        user=UserResponse(
            user_id=str(user.id),
            email=user.email or "",
            display_name=profile.data[0]["display_name"]
        )
    )


@router.get("/me", response_model=UserResponse)
def get_me(current_user: dict = Depends(get_current_user)):
    return current_user
