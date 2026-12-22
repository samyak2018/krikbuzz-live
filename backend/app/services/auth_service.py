from fastapi import HTTPException, status
from starlette.concurrency import run_in_threadpool

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User

from app.schemas.auth import (
    SignupRequest,
    LoginRequest,
    AuthResponse,
    UserResponse,
)

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    DUMMY_PASSWORD_HASH,
)


async def signup(
    db: AsyncSession,
    data: SignupRequest
) -> AuthResponse:

    email = str(data.email).strip().lower()

    result = await db.execute(
        select(User).where(User.email == email)
    )

    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    hashed_password = await run_in_threadpool(
        hash_password,
        data.password
    )

    user = User(
        name=data.name,
        email=email,
        password_hash=hashed_password,
        role="fan",
        is_active=True
    )

    db.add(user)

    try:
        await db.commit()
    except IntegrityError:
        await db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    await db.refresh(user)

    return AuthResponse(
        token=create_access_token(user.id),
        user=UserResponse.model_validate(user)
    )


async def login(
    db: AsyncSession,
    data: LoginRequest
) -> AuthResponse:

    email = str(data.email).strip().lower()

    result = await db.execute(
        select(User).where(User.email == email)
    )

    user = result.scalar_one_or_none()

    stored_hash = (
        user.password_hash
        if user
        else DUMMY_PASSWORD_HASH
    )

    valid_password = await run_in_threadpool(
        verify_password,
        data.password,
        stored_hash
    )

    if not user or not valid_password or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return AuthResponse(
        token=create_access_token(user.id),
        user=UserResponse.model_validate(user)
    )