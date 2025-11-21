"""Dependency injection configuration"""

from typing import Generator
from fastapi import Depends
from sqlalchemy.orm import Session

from ...infrastructure.database import get_db
from ...infrastructure.repositories import (
    SQLAlchemyUserRepository,
    SQLAlchemyProductRepository,
)
from ...infrastructure.security import BcryptPasswordHasher
from ...application.interfaces import (
    UserRepository,
    ProductRepository,
    PasswordHasher,
)
from ...application.use_cases import (
    # User use cases
    CreateUserUseCase,
    GetUserUseCase,
    GetUserByEmailUseCase,
    ListUsersUseCase,
    UpdateUserUseCase,
    DeactivateUserUseCase,
    DeleteUserUseCase,
    # Product use cases
    CreateProductUseCase,
    GetProductUseCase,
    ListProductsUseCase,
    SearchProductsUseCase,
    UpdateProductUseCase,
    AddStockUseCase,
    ReduceStockUseCase,
    DeleteProductUseCase,
)


# ==================== Repository Dependencies ====================


def get_user_repository(db: Session = Depends(get_db)) -> UserRepository:
    """Get user repository"""
    return SQLAlchemyUserRepository(db)


def get_product_repository(db: Session = Depends(get_db)) -> ProductRepository:
    """Get product repository"""
    return SQLAlchemyProductRepository(db)


def get_password_hasher() -> PasswordHasher:
    """Get password hasher"""
    return BcryptPasswordHasher()


# ==================== User Use Case Dependencies ====================


def get_create_user_use_case(
    user_repository: UserRepository = Depends(get_user_repository),
    password_hasher: PasswordHasher = Depends(get_password_hasher),
) -> CreateUserUseCase:
    """Get create user use case"""
    return CreateUserUseCase(user_repository, password_hasher)


def get_get_user_use_case(
    user_repository: UserRepository = Depends(get_user_repository),
) -> GetUserUseCase:
    """Get get user use case"""
    return GetUserUseCase(user_repository)


def get_get_user_by_email_use_case(
    user_repository: UserRepository = Depends(get_user_repository),
) -> GetUserByEmailUseCase:
    """Get get user by email use case"""
    return GetUserByEmailUseCase(user_repository)


def get_list_users_use_case(
    user_repository: UserRepository = Depends(get_user_repository),
) -> ListUsersUseCase:
    """Get list users use case"""
    return ListUsersUseCase(user_repository)


def get_update_user_use_case(
    user_repository: UserRepository = Depends(get_user_repository),
) -> UpdateUserUseCase:
    """Get update user use case"""
    return UpdateUserUseCase(user_repository)


def get_deactivate_user_use_case(
    user_repository: UserRepository = Depends(get_user_repository),
) -> DeactivateUserUseCase:
    """Get deactivate user use case"""
    return DeactivateUserUseCase(user_repository)


def get_delete_user_use_case(
    user_repository: UserRepository = Depends(get_user_repository),
) -> DeleteUserUseCase:
    """Get delete user use case"""
    return DeleteUserUseCase(user_repository)


# ==================== Product Use Case Dependencies ====================


def get_create_product_use_case(
    product_repository: ProductRepository = Depends(get_product_repository),
) -> CreateProductUseCase:
    """Get create product use case"""
    return CreateProductUseCase(product_repository)


def get_get_product_use_case(
    product_repository: ProductRepository = Depends(get_product_repository),
) -> GetProductUseCase:
    """Get get product use case"""
    return GetProductUseCase(product_repository)


def get_list_products_use_case(
    product_repository: ProductRepository = Depends(get_product_repository),
) -> ListProductsUseCase:
    """Get list products use case"""
    return ListProductsUseCase(product_repository)


def get_search_products_use_case(
    product_repository: ProductRepository = Depends(get_product_repository),
) -> SearchProductsUseCase:
    """Get search products use case"""
    return SearchProductsUseCase(product_repository)


def get_update_product_use_case(
    product_repository: ProductRepository = Depends(get_product_repository),
) -> UpdateProductUseCase:
    """Get update product use case"""
    return UpdateProductUseCase(product_repository)


def get_add_stock_use_case(
    product_repository: ProductRepository = Depends(get_product_repository),
) -> AddStockUseCase:
    """Get add stock use case"""
    return AddStockUseCase(product_repository)


def get_reduce_stock_use_case(
    product_repository: ProductRepository = Depends(get_product_repository),
) -> ReduceStockUseCase:
    """Get reduce stock use case"""
    return ReduceStockUseCase(product_repository)


def get_delete_product_use_case(
    product_repository: ProductRepository = Depends(get_product_repository),
) -> DeleteProductUseCase:
    """Get delete product use case"""
    return DeleteProductUseCase(product_repository)
