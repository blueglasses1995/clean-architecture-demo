"""Use cases"""

from dataclasses import dataclass
from typing import List, Optional
from uuid import UUID

from ...domain.entities import User, Product
from ...domain.value_objects import Email, Money
from ...domain.exceptions import (
    DuplicateEntityError,
    EntityNotFoundError,
    BusinessRuleViolationError,
)
from ..interfaces import UserRepository, ProductRepository, PasswordHasher


# ==================== User Use Cases ====================


@dataclass
class CreateUserCommand:
    """Create user command"""

    email: str
    name: str
    password: str
    is_superuser: bool = False


class CreateUserUseCase:
    """Create user use case"""

    def __init__(
        self,
        user_repository: UserRepository,
        password_hasher: PasswordHasher,
    ):
        self._user_repository = user_repository
        self._password_hasher = password_hasher

    def execute(self, command: CreateUserCommand) -> User:
        """Execute use case"""
        # Check if user already exists
        if self._user_repository.exists_by_email(command.email):
            raise DuplicateEntityError(f"User with email {command.email} already exists")

        # Hash password
        hashed_password = self._password_hasher.hash(command.password)

        # Create user entity
        user = User.create(
            email=command.email,
            name=command.name,
            hashed_password=hashed_password,
            is_superuser=command.is_superuser,
        )

        # Save user
        self._user_repository.save(user)

        return user


class GetUserUseCase:
    """Get user use case"""

    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    def execute(self, user_id: UUID) -> User:
        """Execute use case"""
        user = self._user_repository.find_by_id(user_id)
        if not user:
            raise EntityNotFoundError(f"User with ID {user_id} not found")
        return user


class GetUserByEmailUseCase:
    """Get user by email use case"""

    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    def execute(self, email: str) -> User:
        """Execute use case"""
        user = self._user_repository.find_by_email(email)
        if not user:
            raise EntityNotFoundError(f"User with email {email} not found")
        return user


class ListUsersUseCase:
    """List users use case"""

    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    def execute(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Execute use case"""
        return self._user_repository.find_all(skip=skip, limit=limit)


@dataclass
class UpdateUserCommand:
    """Update user command"""

    user_id: UUID
    name: Optional[str] = None
    email: Optional[str] = None


class UpdateUserUseCase:
    """Update user use case"""

    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    def execute(self, command: UpdateUserCommand) -> User:
        """Execute use case"""
        # Find user
        user = self._user_repository.find_by_id(command.user_id)
        if not user:
            raise EntityNotFoundError(f"User with ID {command.user_id} not found")

        # Update name
        if command.name is not None:
            user.update_name(command.name)

        # Update email
        if command.email is not None:
            # Check if email is already taken by another user
            existing_user = self._user_repository.find_by_email(command.email)
            if existing_user and existing_user.id != user.id:
                raise DuplicateEntityError(f"Email {command.email} is already taken")
            user.change_email(command.email)

        # Save user
        self._user_repository.save(user)

        return user


class DeactivateUserUseCase:
    """Deactivate user use case"""

    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    def execute(self, user_id: UUID) -> User:
        """Execute use case"""
        user = self._user_repository.find_by_id(user_id)
        if not user:
            raise EntityNotFoundError(f"User with ID {user_id} not found")

        user.deactivate()
        self._user_repository.save(user)

        return user


class DeleteUserUseCase:
    """Delete user use case"""

    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    def execute(self, user_id: UUID) -> None:
        """Execute use case"""
        if not self._user_repository.delete(user_id):
            raise EntityNotFoundError(f"User with ID {user_id} not found")


# ==================== Product Use Cases ====================


@dataclass
class CreateProductCommand:
    """Create product command"""

    name: str
    description: str
    price: float
    currency: str
    stock: int


class CreateProductUseCase:
    """Create product use case"""

    def __init__(self, product_repository: ProductRepository):
        self._product_repository = product_repository

    def execute(self, command: CreateProductCommand) -> Product:
        """Execute use case"""
        # Create money value object
        price = Money(command.price, command.currency)

        # Create product entity
        product = Product.create(
            name=command.name,
            description=command.description,
            price=price,
            stock=command.stock,
        )

        # Save product
        self._product_repository.save(product)

        return product


class GetProductUseCase:
    """Get product use case"""

    def __init__(self, product_repository: ProductRepository):
        self._product_repository = product_repository

    def execute(self, product_id: UUID) -> Product:
        """Execute use case"""
        product = self._product_repository.find_by_id(product_id)
        if not product:
            raise EntityNotFoundError(f"Product with ID {product_id} not found")
        return product


class ListProductsUseCase:
    """List products use case"""

    def __init__(self, product_repository: ProductRepository):
        self._product_repository = product_repository

    def execute(self, skip: int = 0, limit: int = 100, available_only: bool = False) -> List[Product]:
        """Execute use case"""
        return self._product_repository.find_all(
            skip=skip,
            limit=limit,
            available_only=available_only,
        )


class SearchProductsUseCase:
    """Search products use case"""

    def __init__(self, product_repository: ProductRepository):
        self._product_repository = product_repository

    def execute(self, name: str, skip: int = 0, limit: int = 100) -> List[Product]:
        """Execute use case"""
        return self._product_repository.search_by_name(name, skip=skip, limit=limit)


@dataclass
class UpdateProductCommand:
    """Update product command"""

    product_id: UUID
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    currency: Optional[str] = None


class UpdateProductUseCase:
    """Update product use case"""

    def __init__(self, product_repository: ProductRepository):
        self._product_repository = product_repository

    def execute(self, command: UpdateProductCommand) -> Product:
        """Execute use case"""
        # Find product
        product = self._product_repository.find_by_id(command.product_id)
        if not product:
            raise EntityNotFoundError(f"Product with ID {command.product_id} not found")

        # Update details
        product.update_details(name=command.name, description=command.description)

        # Update price
        if command.price is not None:
            currency = command.currency or product.price.currency
            new_price = Money(command.price, currency)
            product.update_price(new_price)

        # Save product
        self._product_repository.save(product)

        return product


@dataclass
class UpdateStockCommand:
    """Update stock command"""

    product_id: UUID
    quantity: int


class AddStockUseCase:
    """Add stock use case"""

    def __init__(self, product_repository: ProductRepository):
        self._product_repository = product_repository

    def execute(self, command: UpdateStockCommand) -> Product:
        """Execute use case"""
        product = self._product_repository.find_by_id(command.product_id)
        if not product:
            raise EntityNotFoundError(f"Product with ID {command.product_id} not found")

        product.add_stock(command.quantity)
        self._product_repository.save(product)

        return product


class ReduceStockUseCase:
    """Reduce stock use case"""

    def __init__(self, product_repository: ProductRepository):
        self._product_repository = product_repository

    def execute(self, command: UpdateStockCommand) -> Product:
        """Execute use case"""
        product = self._product_repository.find_by_id(command.product_id)
        if not product:
            raise EntityNotFoundError(f"Product with ID {command.product_id} not found")

        product.reduce_stock(command.quantity)
        self._product_repository.save(product)

        return product


class DeleteProductUseCase:
    """Delete product use case"""

    def __init__(self, product_repository: ProductRepository):
        self._product_repository = product_repository

    def execute(self, product_id: UUID) -> None:
        """Execute use case"""
        if not self._product_repository.delete(product_id):
            raise EntityNotFoundError(f"Product with ID {product_id} not found")
