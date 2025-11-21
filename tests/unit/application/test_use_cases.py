"""Test use cases"""

import pytest
from unittest.mock import Mock
from uuid import uuid4

from src.domain.entities import User, Product
from src.domain.value_objects import Email, Money
from src.domain.exceptions import DuplicateEntityError, EntityNotFoundError
from src.application.interfaces import UserRepository, ProductRepository, PasswordHasher
from src.application.use_cases import (
    CreateUserUseCase,
    CreateUserCommand,
    GetUserUseCase,
    CreateProductUseCase,
    CreateProductCommand,
    GetProductUseCase,
)


class TestCreateUserUseCase:
    """Test CreateUserUseCase"""

    def test_create_user_success(self) -> None:
        """Test creating a user successfully"""
        # Arrange
        user_repository = Mock(spec=UserRepository)
        password_hasher = Mock(spec=PasswordHasher)

        user_repository.exists_by_email.return_value = False
        password_hasher.hash.return_value = "hashed_password"

        use_case = CreateUserUseCase(user_repository, password_hasher)
        command = CreateUserCommand(
            email="test@example.com",
            name="Test User",
            password="password123",
        )

        # Act
        user = use_case.execute(command)

        # Assert
        assert user.email == Email("test@example.com")
        assert user.name == "Test User"
        assert user.hashed_password == "hashed_password"
        user_repository.save.assert_called_once()
        password_hasher.hash.assert_called_once_with("password123")

    def test_create_user_duplicate_email(self) -> None:
        """Test creating a user with duplicate email raises error"""
        # Arrange
        user_repository = Mock(spec=UserRepository)
        password_hasher = Mock(spec=PasswordHasher)

        user_repository.exists_by_email.return_value = True

        use_case = CreateUserUseCase(user_repository, password_hasher)
        command = CreateUserCommand(
            email="test@example.com",
            name="Test User",
            password="password123",
        )

        # Act & Assert
        with pytest.raises(DuplicateEntityError):
            use_case.execute(command)

        user_repository.save.assert_not_called()


class TestGetUserUseCase:
    """Test GetUserUseCase"""

    def test_get_user_success(self) -> None:
        """Test getting a user successfully"""
        # Arrange
        user_repository = Mock(spec=UserRepository)
        user_id = uuid4()
        expected_user = User.create(
            email="test@example.com",
            name="Test User",
            hashed_password="hashed_password",
        )
        expected_user.id = user_id

        user_repository.find_by_id.return_value = expected_user

        use_case = GetUserUseCase(user_repository)

        # Act
        user = use_case.execute(user_id)

        # Assert
        assert user.id == user_id
        assert user.email == Email("test@example.com")
        user_repository.find_by_id.assert_called_once_with(user_id)

    def test_get_user_not_found(self) -> None:
        """Test getting a non-existent user raises error"""
        # Arrange
        user_repository = Mock(spec=UserRepository)
        user_id = uuid4()

        user_repository.find_by_id.return_value = None

        use_case = GetUserUseCase(user_repository)

        # Act & Assert
        with pytest.raises(EntityNotFoundError):
            use_case.execute(user_id)


class TestCreateProductUseCase:
    """Test CreateProductUseCase"""

    def test_create_product_success(self) -> None:
        """Test creating a product successfully"""
        # Arrange
        product_repository = Mock(spec=ProductRepository)

        use_case = CreateProductUseCase(product_repository)
        command = CreateProductCommand(
            name="Test Product",
            description="Test Description",
            price=100.0,
            currency="USD",
            stock=10,
        )

        # Act
        product = use_case.execute(command)

        # Assert
        assert product.name == "Test Product"
        assert product.description == "Test Description"
        assert product.price == Money(100.0, "USD")
        assert product.stock == 10
        product_repository.save.assert_called_once()


class TestGetProductUseCase:
    """Test GetProductUseCase"""

    def test_get_product_success(self) -> None:
        """Test getting a product successfully"""
        # Arrange
        product_repository = Mock(spec=ProductRepository)
        product_id = uuid4()
        expected_product = Product.create(
            name="Test Product",
            description="Test Description",
            price=Money(100.0, "USD"),
            stock=10,
        )
        expected_product.id = product_id

        product_repository.find_by_id.return_value = expected_product

        use_case = GetProductUseCase(product_repository)

        # Act
        product = use_case.execute(product_id)

        # Assert
        assert product.id == product_id
        assert product.name == "Test Product"
        product_repository.find_by_id.assert_called_once_with(product_id)

    def test_get_product_not_found(self) -> None:
        """Test getting a non-existent product raises error"""
        # Arrange
        product_repository = Mock(spec=ProductRepository)
        product_id = uuid4()

        product_repository.find_by_id.return_value = None

        use_case = GetProductUseCase(product_repository)

        # Act & Assert
        with pytest.raises(EntityNotFoundError):
            use_case.execute(product_id)
