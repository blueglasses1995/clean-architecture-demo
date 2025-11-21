"""Repository interfaces (Ports)"""

from abc import ABC, abstractmethod
from typing import Optional, List
from uuid import UUID

from ...domain.entities import User, Product


class UserRepository(ABC):
    """User repository interface"""

    @abstractmethod
    def save(self, user: User) -> None:
        """Save user"""
        pass

    @abstractmethod
    def find_by_id(self, user_id: UUID) -> Optional[User]:
        """Find user by ID"""
        pass

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        """Find user by email"""
        pass

    @abstractmethod
    def find_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Find all users"""
        pass

    @abstractmethod
    def delete(self, user_id: UUID) -> bool:
        """Delete user"""
        pass

    @abstractmethod
    def exists_by_email(self, email: str) -> bool:
        """Check if user exists by email"""
        pass


class ProductRepository(ABC):
    """Product repository interface"""

    @abstractmethod
    def save(self, product: Product) -> None:
        """Save product"""
        pass

    @abstractmethod
    def find_by_id(self, product_id: UUID) -> Optional[Product]:
        """Find product by ID"""
        pass

    @abstractmethod
    def find_all(
        self,
        skip: int = 0,
        limit: int = 100,
        available_only: bool = False,
    ) -> List[Product]:
        """Find all products"""
        pass

    @abstractmethod
    def search_by_name(self, name: str, skip: int = 0, limit: int = 100) -> List[Product]:
        """Search products by name"""
        pass

    @abstractmethod
    def delete(self, product_id: UUID) -> bool:
        """Delete product"""
        pass


class PasswordHasher(ABC):
    """Password hasher interface"""

    @abstractmethod
    def hash(self, password: str) -> str:
        """Hash password"""
        pass

    @abstractmethod
    def verify(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password"""
        pass
