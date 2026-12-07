"""FastAPI dependencies."""
from typing import Optional
from uuid import UUID
from fastapi import Depends, HTTPException, status, Header
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.auth import verify_token, extract_user_id, extract_email, AuthError
from app.core.security import verify_api_key
from app.models.user import User
from app.models.api_key import ApiKey


async def get_current_user(
    authorization: str = Header(..., alias="Authorization"),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Get current authenticated user from Supabase JWT.
    Raises 401 if token invalid or user not found.
    """
    # Extract Bearer token
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "INVALID_AUTH_HEADER", "message": "Authorization header must be 'Bearer <token>'"},
        )

    token = authorization[7:]  # Remove "Bearer "

    try:
        # Verify JWT
        payload = await verify_token(token)
        user_id_str = extract_user_id(payload)

        # Convert to UUID
        try:
            user_id = UUID(user_id_str)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"code": "INVALID_USER_ID", "message": "Invalid user ID in token"},
            )

        # Get user from database
        result = await db.execute(select(User).where(User.auth_subject == str(user_id)))
        user = result.scalar_one_or_none()

        if not user:
            from sqlalchemy.dialects.postgresql import insert
            email = extract_email(payload)
            if not email:
                raise HTTPException(401, "Email required")
            await db.execute(insert(User).values(auth_subject=str(user_id), email=email).on_conflict_do_nothing(index_elements=[User.auth_subject]))
            await db.commit()
            user = (await db.execute(select(User).where(User.auth_subject == str(user_id)))).scalar_one()

        return user

    except AuthError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": e.code, "message": e.message},
        )


async def get_current_user_optional(
    authorization: Optional[str] = Header(default=None, alias="Authorization"),
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    """Get current user if token provided, otherwise None."""
    if not authorization or not authorization.startswith("Bearer "):
        return None

    try:
        return await get_current_user(authorization, db)
    except HTTPException:
        return None


async def get_api_key_user(
    authorization: str = Header(..., alias="Authorization"),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Authenticate using API key (for external clients).
    Format: Bearer tmsk_<key>
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "INVALID_AUTH_HEADER", "message": "Authorization header must be 'Bearer <key>'"},
        )

    token = authorization[7:]

    if not token.startswith("tmsk_"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "INVALID_API_KEY_FORMAT", "message": "Invalid API key format"},
        )

    # Hash the provided key to look up
    from app.core.security import hash_api_key
    key_hash = hash_api_key(token)

    result = await db.execute(
        select(ApiKey).where(ApiKey.key_hash == key_hash)
    )
    api_key = result.scalar_one_or_none()

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "INVALID_API_KEY", "message": "Invalid API key"},
        )

    if api_key.is_revoked:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "API_KEY_REVOKED", "message": "API key has been revoked"},
        )

    # Get associated user
    result = await db.execute(select(User).where(User.id == api_key.user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"code": "USER_NOT_FOUND", "message": "API key user not found"},
        )

    # Update last_used_at
    from datetime import datetime, timezone
    api_key.last_used_at = datetime.now(timezone.utc)
    await db.commit()

    return user


def require_scopes(required_scopes: list[str]):
    """Dependency factory to require specific API key scopes."""
    async def check_scopes(
        user: User = Depends(get_api_key_user),
        authorization: str = Header(..., alias="Authorization"),
        db: AsyncSession = Depends(get_db),
    ) -> User:
        token = authorization[7:]
        from app.core.security import hash_api_key
        key_hash = hash_api_key(token)

        result = await db.execute(
            select(ApiKey).where(ApiKey.key_hash == key_hash)
        )
        api_key = result.scalar_one_or_none()

        if not api_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"code": "INVALID_API_KEY", "message": "Invalid API key"},
            )

        # Check scopes
        for scope in required_scopes:
            if scope not in api_key.scopes:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail={"code": "INSUFFICIENT_SCOPE", "message": f"Required scope: {scope}"},
                )

        return user

    return check_scopes

def verification_user(scope):
    async def dependency(authorization: str = Header(...), db: AsyncSession = Depends(get_db)):
        if authorization.startswith('Bearer tmsk_'):
            user=await get_api_key_user(authorization,db)
            return await require_scopes([scope])(user,authorization,db)
        return await get_current_user(authorization,db)
    return dependency
