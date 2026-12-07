"""Auth endpoints for API key management."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID

from app.core.database import get_db
from app.api.deps import get_current_user
from app.schemas.auth import APIKeyCreate, APIKeyResponse, APIKeyListResponse
from app.schemas.base import ErrorResponse
from app.models.user import User
from app.models.api_key import ApiKey
from app.core.security import generate_api_key

router = APIRouter(prefix="/api/v1", tags=["auth"])


@router.post(
    "/api-keys",
    response_model=APIKeyResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        401: {"model": ErrorResponse},
        422: {"model": ErrorResponse},
    },
)
async def create_api_key(
    request: APIKeyCreate,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Create a new API key for external access."""
    plain_key, key_hash = generate_api_key()

    api_key = ApiKey(
        user_id=user.id,
        key_hash=key_hash,
        key_prefix=plain_key[:8],  # tmsk_abc123...
        scopes=request.scopes,
        name=request.name,
        description=request.description,
    )
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)

    return APIKeyResponse(
        key_id=api_key.id,
        name=api_key.name,
        description=api_key.description,
        scopes=api_key.scopes,
        prefix=api_key.key_prefix,
        plain_key=plain_key,  # Only returned once!
        created_at=api_key.created_at,
        revoked_at=api_key.revoked_at,
    )


@router.get(
    "/api-keys",
    response_model=APIKeyListResponse,
    responses={
        401: {"model": ErrorResponse},
    },
)
async def list_api_keys(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List all API keys for the current user (without plain keys)."""
    result = await db.execute(
        select(ApiKey).where(ApiKey.user_id == user.id).order_by(ApiKey.created_at.desc())
    )
    keys = result.scalars().all()

    return APIKeyListResponse(
        keys=[
            APIKeyResponse(
                key_id=k.id,
                name=k.name,
                description=k.description,
                scopes=k.scopes,
                prefix=k.key_prefix,
                plain_key=None,
                created_at=k.created_at,
                revoked_at=k.revoked_at,
            )
            for k in keys
        ]
    )


@router.delete(
    "/api-keys/{key_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        401: {"model": ErrorResponse},
        403: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
async def revoke_api_key(
    key_id: UUID,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Revoke an API key."""
    from datetime import datetime, timezone

    result = await db.execute(
        select(ApiKey).where(ApiKey.id == key_id, ApiKey.user_id == user.id)
    )
    api_key = result.scalar_one_or_none()

    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "API_KEY_NOT_FOUND", "message": "API key not found"},
        )

    api_key.revoked_at = datetime.now(timezone.utc)
    await db.commit()