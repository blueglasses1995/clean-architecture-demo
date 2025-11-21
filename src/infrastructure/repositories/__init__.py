"""Repository implementations"""

from typing import List, Optional
from uuid import UUID
from sqlalchemy.orm import Session

from ...application.interfaces import UserRepository, ProductRepository
from ...domain.entities import User, Product
from ...domain.value_objects import Email, Money
from ..database.models import UserModel, ProductModel


class SQLAlchemyUserRepository(UserRepository):
    """SQLAlchemy user repository implementation"""

    def __init__(self, session: Session):
        self._session = session

    def save(self, user: User) -> None:
        """Save user"""
        user_model = self._session.query(UserModel).filter_by(id=user.id).first()

        if user_model:
            # Update existing user
            user_model.email = str(user.email)
            user_model.name = user.name
            user_model.hashed_password = user.hashed_password
            user_model.is_active = user.is_active
            user_model.is_superuser = user.is_superuser
            user_model.updated_at = user.updated_at
        else:
            # Create new user
            user_model = UserModel(
                id=user.id,
                email=str(user.email),
                name=user.name,
                hashed_password=user.hashed_password,
                is_active=user.is_active,
                is_superuser=user.is_superuser,
                created_at=user.created_at,
                updated_at=user.updated_at,
            )
            self._session.add(user_model)

        self._session.commit()
        self._session.refresh(user_model)

    def find_by_id(self, user_id: UUID) -> Optional[User]:
        """Find user by ID"""
        user_model = self._session.query(UserModel).filter_by(id=user_id).first()
        return self._to_entity(user_model) if user_model else None

    def find_by_email(self, email: str) -> Optional[User]:
        """Find user by email"""
        user_model = self._session.query(UserModel).filter_by(email=email).first()
        return self._to_entity(user_model) if user_model else None

    def find_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        """Find all users"""
        user_models = self._session.query(UserModel).offset(skip).limit(limit).all()
        return [self._to_entity(model) for model in user_models]

    def delete(self, user_id: UUID) -> bool:
        """Delete user"""
        user_model = self._session.query(UserModel).filter_by(id=user_id).first()
        if not user_model:
            return False

        self._session.delete(user_model)
        self._session.commit()
        return True

    def exists_by_email(self, email: str) -> bool:
        """Check if user exists by email"""
        return self._session.query(UserModel).filter_by(email=email).first() is not None

    @staticmethod
    def _to_entity(model: UserModel) -> User:
        """Convert model to entity"""
        return User(
            id=model.id,
            email=Email(model.email),
            name=model.name,
            hashed_password=model.hashed_password,
            is_active=model.is_active,
            is_superuser=model.is_superuser,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )


class SQLAlchemyProductRepository(ProductRepository):
    """SQLAlchemy product repository implementation"""

    def __init__(self, session: Session):
        self._session = session

    def save(self, product: Product) -> None:
        """Save product"""
        product_model = self._session.query(ProductModel).filter_by(id=product.id).first()

        if product_model:
            # Update existing product
            product_model.name = product.name
            product_model.description = product.description
            product_model.price_amount = product.price.amount
            product_model.price_currency = product.price.currency
            product_model.stock = product.stock
            product_model.is_available = product.is_available
            product_model.updated_at = product.updated_at
        else:
            # Create new product
            product_model = ProductModel(
                id=product.id,
                name=product.name,
                description=product.description,
                price_amount=product.price.amount,
                price_currency=product.price.currency,
                stock=product.stock,
                is_available=product.is_available,
                created_at=product.created_at,
                updated_at=product.updated_at,
            )
            self._session.add(product_model)

        self._session.commit()
        self._session.refresh(product_model)

    def find_by_id(self, product_id: UUID) -> Optional[Product]:
        """Find product by ID"""
        product_model = self._session.query(ProductModel).filter_by(id=product_id).first()
        return self._to_entity(product_model) if product_model else None

    def find_all(
        self,
        skip: int = 0,
        limit: int = 100,
        available_only: bool = False,
    ) -> List[Product]:
        """Find all products"""
        query = self._session.query(ProductModel)

        if available_only:
            query = query.filter_by(is_available=True)

        product_models = query.offset(skip).limit(limit).all()
        return [self._to_entity(model) for model in product_models]

    def search_by_name(self, name: str, skip: int = 0, limit: int = 100) -> List[Product]:
        """Search products by name"""
        product_models = (
            self._session.query(ProductModel)
            .filter(ProductModel.name.ilike(f"%{name}%"))
            .offset(skip)
            .limit(limit)
            .all()
        )
        return [self._to_entity(model) for model in product_models]

    def delete(self, product_id: UUID) -> bool:
        """Delete product"""
        product_model = self._session.query(ProductModel).filter_by(id=product_id).first()
        if not product_model:
            return False

        self._session.delete(product_model)
        self._session.commit()
        return True

    @staticmethod
    def _to_entity(model: ProductModel) -> Product:
        """Convert model to entity"""
        return Product(
            id=model.id,
            name=model.name,
            description=model.description,
            price=Money(model.price_amount, model.price_currency),
            stock=model.stock,
            is_available=model.is_available,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
