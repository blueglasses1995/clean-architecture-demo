"""API schemas (DTOs)"""

from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field, field_validator


# ==================== User Schemas ====================


class UserCreateRequest(BaseModel):
    """User creation request"""

    email: EmailStr
    name: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=8, max_length=100)
    is_superuser: bool = False

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Name must not be blank")
        return v.strip()


class UserUpdateRequest(BaseModel):
    """User update request"""

    name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError("Name must not be blank")
        return v.strip() if v else None


class UserResponse(BaseModel):
    """User response"""

    id: UUID
    email: str
    name: str
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """User list response"""

    users: list[UserResponse]
    total: int
    skip: int
    limit: int


# ==================== Product Schemas ====================


class MoneySchema(BaseModel):
    """Money schema"""

    amount: float = Field(..., ge=0)
    currency: str = Field(..., min_length=3, max_length=3)


class ProductCreateRequest(BaseModel):
    """Product creation request"""

    name: str = Field(..., min_length=1, max_length=200)
    description: str = Field(default="", max_length=1000)
    price: float = Field(..., gt=0)
    currency: str = Field(default="USD", min_length=3, max_length=3)
    stock: int = Field(..., ge=0)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Name must not be blank")
        return v.strip()

    @field_validator("currency")
    @classmethod
    def currency_must_be_uppercase(cls, v: str) -> str:
        return v.upper()


class ProductUpdateRequest(BaseModel):
    """Product update request"""

    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    price: Optional[float] = Field(None, gt=0)
    currency: Optional[str] = Field(None, min_length=3, max_length=3)

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError("Name must not be blank")
        return v.strip() if v else None

    @field_validator("currency")
    @classmethod
    def currency_must_be_uppercase(cls, v: Optional[str]) -> Optional[str]:
        return v.upper() if v else None


class StockUpdateRequest(BaseModel):
    """Stock update request"""

    quantity: int = Field(..., gt=0)


class ProductResponse(BaseModel):
    """Product response"""

    id: UUID
    name: str
    description: str
    price: MoneySchema
    stock: int
    is_available: bool
    created_at: datetime
    updated_at: datetime

    @classmethod
    def from_entity(cls, product) -> "ProductResponse":
        """Create from entity"""
        return cls(
            id=product.id,
            name=product.name,
            description=product.description,
            price=MoneySchema(
                amount=product.price.amount,
                currency=product.price.currency,
            ),
            stock=product.stock,
            is_available=product.is_available,
            created_at=product.created_at,
            updated_at=product.updated_at,
        )


class ProductListResponse(BaseModel):
    """Product list response"""

    products: list[ProductResponse]
    total: int
    skip: int
    limit: int


# ==================== Error Schemas ====================


class ErrorResponse(BaseModel):
    """Error response"""

    detail: str
    error_type: Optional[str] = None
