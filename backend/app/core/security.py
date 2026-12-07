"""Security utilities: password hashing, API key hashing."""
import secrets
import hashlib
from passlib.context import CryptContext

# Password hashing context (bcrypt)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)


def generate_api_key() -> tuple[str, str]:
    """
    Generate a new API key and its hash.
    Returns (plain_key, key_hash)
    """
    # Generate a secure random key: tmsk_<random>
    random_part = secrets.token_urlsafe(32)
    plain_key = f"tmsk_{random_part}"

    # Hash for storage (SHA-256)
    key_hash = hashlib.sha256(plain_key.encode()).hexdigest()

    return plain_key, key_hash


def hash_api_key(plain_key: str) -> str:
    """Hash an API key for storage."""
    return hashlib.sha256(plain_key.encode()).hexdigest()


def verify_api_key(plain_key: str, key_hash: str) -> bool:
    """Verify an API key against its hash."""
    return hashlib.sha256(plain_key.encode()).hexdigest() == key_hash