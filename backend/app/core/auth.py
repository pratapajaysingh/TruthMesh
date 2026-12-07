"""JWT Authentication using Supabase RS256 tokens with JWKS verification."""
import logging
from typing import Dict, Optional
from datetime import datetime, timezone

import httpx
from jose import jwt, JWTError
from jose.utils import base64url_decode
from cryptography.hazmat.primitives.asymmetric import rsa, ec
from cryptography.hazmat.primitives import serialization

from app.core.config import settings

logger = logging.getLogger(__name__)

# In-memory JWKS cache with timestamp
_jwks_cache: Optional[Dict] = None
_jwks_fetched_at: Optional[datetime] = None
_JWKS_CACHE_TTL_SECONDS = 3600  # 1 hour


class AuthError(Exception):
    """Authentication error with details."""
    def __init__(self, message: str, code: str = "AUTH_ERROR"):
        self.message = message
        self.code = code
        super().__init__(message)


async def fetch_jwks() -> Dict:
    """Fetch JWKS from Supabase with caching."""
    global _jwks_cache, _jwks_fetched_at

    now = datetime.now(timezone.utc)
    if (
        _jwks_cache is not None
        and _jwks_fetched_at is not None
        and (now - _jwks_fetched_at).total_seconds() < _JWKS_CACHE_TTL_SECONDS
    ):
        return _jwks_cache

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(settings.supabase_jwks_url)
            response.raise_for_status()
            _jwks_cache = response.json()
            _jwks_fetched_at = now
            logger.info("JWKS fetched and cached successfully")
            return _jwks_cache
    except httpx.HTTPError as e:
        logger.error(f"Failed to fetch JWKS: {e}")
        if _jwks_cache is not None:
            logger.warning("Using stale JWKS cache")
            return _jwks_cache
        raise AuthError("Unable to fetch authentication keys", "JWKS_FETCH_FAILED")


def jwk_to_public_key(jwk: Dict):
    """Convert RSA or EC JWK to public key."""

    if jwk.get("kty") == "RSA" and jwk.get("alg") == "RS256":
        n = int.from_bytes(
            base64url_decode(jwk["n"].encode()), "big"
        )
        e = int.from_bytes(
            base64url_decode(jwk["e"].encode()), "big"
        )

        return rsa.RSAPublicNumbers(e, n).public_key()

    if jwk.get("kty") == "EC" and jwk.get("alg") == "ES256":
        if jwk.get("crv") != "P-256":
            raise AuthError("Unsupported EC curve", "UNSUPPORTED_CURVE")

        x = int.from_bytes(
            base64url_decode(jwk["x"].encode()), "big"
        )
        y = int.from_bytes(
            base64url_decode(jwk["y"].encode()), "big"
        )

        return ec.EllipticCurvePublicNumbers(
            x, y, ec.SECP256R1()
        ).public_key()

    raise AuthError("Unsupported key type", "UNSUPPORTED_KEY")

async def get_public_key(kid: str):
    """Get RSA public key for the given key ID."""
    jwks = await fetch_jwks()
    key_data = next((k for k in jwks.get("keys", []) if k.get("kid") == kid), None)

    if not key_data:
        raise AuthError(f"Key with kid '{kid}' not found in JWKS", "KEY_NOT_FOUND")

    if key_data.get("alg") not in ("RS256", "ES256"):
        raise AuthError(f"Unsupported algorithm: {key_data.get('alg')}", "UNSUPPORTED_ALG")

    return jwk_to_public_key(key_data)


async def verify_token(token: str) -> Dict:
    """
    Verify Supabase JWT token using RS256 and JWKS.

    Returns the decoded payload if valid.
    Raises AuthError if invalid.
    """
    try:
        # Get unverified header to extract kid
        header = jwt.get_unverified_header(token)
        kid = header.get("kid")

        if not kid:
            raise AuthError("Token missing 'kid' header", "MISSING_KID")

        # Get public key
        public_key = await get_public_key(kid)

        # Verify and decode
        payload = jwt.decode(
            token,
            public_key,
            algorithms=["RS256", "ES256"],
            audience=settings.supabase_audience,
            issuer=settings.supabase_issuer,
            options={
                "verify_signature": True,
                "verify_aud": True,
                "verify_iss": True,
                "verify_exp": True,
                "verify_iat": True,
            },
        )

        logger.debug(f"Token verified for user: {payload.get('sub')}")
        return payload

    except JWTError as e:
        logger.warning(f"JWT verification failed: {e}")
        raise AuthError(f"Invalid token: {str(e)}", "INVALID_TOKEN")
    except AuthError:
        raise
    except Exception as e:
        logger.error(f"Unexpected auth error: {e}")
        raise AuthError("Authentication failed", "AUTH_FAILED")


def extract_user_id(payload: Dict) -> str:
    """Extract user ID (sub) from token payload."""
    user_id = payload.get("sub")
    if not user_id:
        raise AuthError("Token missing 'sub' claim", "MISSING_SUB")
    return user_id


def extract_email(payload: Dict) -> Optional[str]:
    """Extract email from token payload."""
    return payload.get("email")