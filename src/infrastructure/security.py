"""Security implementations"""

from passlib.context import CryptContext
from ...application.interfaces import PasswordHasher


class BcryptPasswordHasher(PasswordHasher):
    """Bcrypt password hasher implementation"""

    def __init__(self) -> None:
        self._context = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def hash(self, password: str) -> str:
        """Hash password"""
        return self._context.hash(password)

    def verify(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password"""
        return self._context.verify(plain_password, hashed_password)
