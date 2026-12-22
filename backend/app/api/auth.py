from fastapi import APIRouter, status

from app.core.dependencies import (
    DatabaseSession,
    CurrentUser,
)

from app.schemas.auth import (
    SignupRequest,
    LoginRequest,
    AuthResponse,
    UserResponse,
)

from app.services.auth_service import signup, login


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


@router.post(
    "/signup",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED
)
async def signup_endpoint(
    data: SignupRequest,
    db: DatabaseSession
):
    return await signup(db, data)


@router.post(
    "/login",
    response_model=AuthResponse
)
async def login_endpoint(
    data: LoginRequest,
    db: DatabaseSession
):
    return await login(db, data)


@router.get(
    "/me",
    response_model=UserResponse
)
async def get_me(current_user: CurrentUser):
    return current_user