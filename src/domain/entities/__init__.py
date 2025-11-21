"""Domain entities"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from ..value_objects import Email, Money
from ..exceptions import BusinessRuleViolationError, ValidationError


@dataclass
class User:
    """User entity"""

    id: UUID
    email: Email
    name: str
    hashed_password: str
    is_active: bool = True
    is_superuser: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        """Validate user data"""
        if not self.name or len(self.name.strip()) == 0:
            raise ValidationError("User name cannot be empty")
        if len(self.name) > 100:
            raise ValidationError("User name is too long (max 100 characters)")

    @classmethod
    def create(
        cls,
        email: str,
        name: str,
        hashed_password: str,
        is_superuser: bool = False,
    ) -> "User":
        """Create a new user"""
        return cls(
            id=uuid4(),
            email=Email(email),
            name=name.strip(),
            hashed_password=hashed_password,
            is_superuser=is_superuser,
        )

    def deactivate(self) -> None:
        """Deactivate user"""
        if not self.is_active:
            raise BusinessRuleViolationError("User is already inactive")
        self.is_active = False
        self.updated_at = datetime.utcnow()

    def activate(self) -> None:
        """Activate user"""
        if self.is_active:
            raise BusinessRuleViolationError("User is already active")
        self.is_active = True
        self.updated_at = datetime.utcnow()

    def change_email(self, new_email: str) -> None:
        """Change email address"""
        self.email = Email(new_email)
        self.updated_at = datetime.utcnow()

    def update_name(self, new_name: str) -> None:
        """Update user name"""
        if not new_name or len(new_name.strip()) == 0:
            raise ValidationError("User name cannot be empty")
        if len(new_name) > 100:
            raise ValidationError("User name is too long (max 100 characters)")
        self.name = new_name.strip()
        self.updated_at = datetime.utcnow()

    def update_password(self, new_hashed_password: str) -> None:
        """Update password"""
        self.hashed_password = new_hashed_password
        self.updated_at = datetime.utcnow()


@dataclass
class Product:
    """Product entity"""

    id: UUID
    name: str
    description: str
    price: Money
    stock: int
    is_available: bool = True
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)

    def __post_init__(self) -> None:
        """Validate product data"""
        if not self.name or len(self.name.strip()) == 0:
            raise ValidationError("Product name cannot be empty")
        if len(self.name) > 200:
            raise ValidationError("Product name is too long (max 200 characters)")
        if self.stock < 0:
            raise ValidationError("Stock cannot be negative")

    @classmethod
    def create(
        cls,
        name: str,
        description: str,
        price: Money,
        stock: int,
    ) -> "Product":
        """Create a new product"""
        return cls(
            id=uuid4(),
            name=name.strip(),
            description=description.strip(),
            price=price,
            stock=stock,
        )

    def update_price(self, new_price: Money) -> None:
        """Update product price"""
        if new_price.currency != self.price.currency:
            raise BusinessRuleViolationError("Cannot change product currency")
        self.price = new_price
        self.updated_at = datetime.utcnow()

    def add_stock(self, quantity: int) -> None:
        """Add stock"""
        if quantity <= 0:
            raise ValidationError("Quantity must be positive")
        self.stock += quantity
        self.updated_at = datetime.utcnow()

    def reduce_stock(self, quantity: int) -> None:
        """Reduce stock"""
        if quantity <= 0:
            raise ValidationError("Quantity must be positive")
        if self.stock < quantity:
            raise BusinessRuleViolationError(
                f"Insufficient stock. Available: {self.stock}, Requested: {quantity}"
            )
        self.stock -= quantity
        self.updated_at = datetime.utcnow()

    def make_available(self) -> None:
        """Make product available"""
        if self.is_available:
            raise BusinessRuleViolationError("Product is already available")
        self.is_available = True
        self.updated_at = datetime.utcnow()

    def make_unavailable(self) -> None:
        """Make product unavailable"""
        if not self.is_available:
            raise BusinessRuleViolationError("Product is already unavailable")
        self.is_available = False
        self.updated_at = datetime.utcnow()

    def update_details(self, name: Optional[str] = None, description: Optional[str] = None) -> None:
        """Update product details"""
        if name is not None:
            if not name or len(name.strip()) == 0:
                raise ValidationError("Product name cannot be empty")
            if len(name) > 200:
                raise ValidationError("Product name is too long (max 200 characters)")
            self.name = name.strip()

        if description is not None:
            self.description = description.strip()

        self.updated_at = datetime.utcnow()
