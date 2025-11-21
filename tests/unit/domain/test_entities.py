"""Test domain entities"""

import pytest
from uuid import uuid4
from datetime import datetime

from src.domain.entities import User, Product
from src.domain.value_objects import Email, Money
from src.domain.exceptions import ValidationError, BusinessRuleViolationError


class TestUser:
    """Test User entity"""

    def test_create_user(self) -> None:
        """Test creating a user"""
        user = User.create(
            email="test@example.com",
            name="Test User",
            hashed_password="hashed_password",
        )

        assert user.id is not None
        assert user.email == Email("test@example.com")
        assert user.name == "Test User"
        assert user.hashed_password == "hashed_password"
        assert user.is_active is True
        assert user.is_superuser is False

    def test_create_user_with_empty_name(self) -> None:
        """Test creating a user with empty name raises error"""
        with pytest.raises(ValidationError):
            User.create(
                email="test@example.com",
                name="",
                hashed_password="hashed_password",
            )

    def test_deactivate_user(self) -> None:
        """Test deactivating a user"""
        user = User.create(
            email="test@example.com",
            name="Test User",
            hashed_password="hashed_password",
        )

        user.deactivate()

        assert user.is_active is False

    def test_deactivate_already_inactive_user(self) -> None:
        """Test deactivating an already inactive user raises error"""
        user = User.create(
            email="test@example.com",
            name="Test User",
            hashed_password="hashed_password",
        )
        user.deactivate()

        with pytest.raises(BusinessRuleViolationError):
            user.deactivate()

    def test_activate_user(self) -> None:
        """Test activating a user"""
        user = User.create(
            email="test@example.com",
            name="Test User",
            hashed_password="hashed_password",
        )
        user.deactivate()

        user.activate()

        assert user.is_active is True

    def test_change_email(self) -> None:
        """Test changing user email"""
        user = User.create(
            email="test@example.com",
            name="Test User",
            hashed_password="hashed_password",
        )

        user.change_email("new@example.com")

        assert user.email == Email("new@example.com")

    def test_update_name(self) -> None:
        """Test updating user name"""
        user = User.create(
            email="test@example.com",
            name="Test User",
            hashed_password="hashed_password",
        )

        user.update_name("New Name")

        assert user.name == "New Name"


class TestProduct:
    """Test Product entity"""

    def test_create_product(self) -> None:
        """Test creating a product"""
        product = Product.create(
            name="Test Product",
            description="Test Description",
            price=Money(100.0, "USD"),
            stock=10,
        )

        assert product.id is not None
        assert product.name == "Test Product"
        assert product.description == "Test Description"
        assert product.price == Money(100.0, "USD")
        assert product.stock == 10
        assert product.is_available is True

    def test_create_product_with_empty_name(self) -> None:
        """Test creating a product with empty name raises error"""
        with pytest.raises(ValidationError):
            Product.create(
                name="",
                description="Test Description",
                price=Money(100.0, "USD"),
                stock=10,
            )

    def test_add_stock(self) -> None:
        """Test adding stock"""
        product = Product.create(
            name="Test Product",
            description="Test Description",
            price=Money(100.0, "USD"),
            stock=10,
        )

        product.add_stock(5)

        assert product.stock == 15

    def test_reduce_stock(self) -> None:
        """Test reducing stock"""
        product = Product.create(
            name="Test Product",
            description="Test Description",
            price=Money(100.0, "USD"),
            stock=10,
        )

        product.reduce_stock(5)

        assert product.stock == 5

    def test_reduce_stock_insufficient(self) -> None:
        """Test reducing more stock than available raises error"""
        product = Product.create(
            name="Test Product",
            description="Test Description",
            price=Money(100.0, "USD"),
            stock=10,
        )

        with pytest.raises(BusinessRuleViolationError):
            product.reduce_stock(15)

    def test_update_price(self) -> None:
        """Test updating product price"""
        product = Product.create(
            name="Test Product",
            description="Test Description",
            price=Money(100.0, "USD"),
            stock=10,
        )

        product.update_price(Money(150.0, "USD"))

        assert product.price == Money(150.0, "USD")

    def test_make_unavailable(self) -> None:
        """Test making product unavailable"""
        product = Product.create(
            name="Test Product",
            description="Test Description",
            price=Money(100.0, "USD"),
            stock=10,
        )

        product.make_unavailable()

        assert product.is_available is False

    def test_make_available(self) -> None:
        """Test making product available"""
        product = Product.create(
            name="Test Product",
            description="Test Description",
            price=Money(100.0, "USD"),
            stock=10,
        )
        product.make_unavailable()

        product.make_available()

        assert product.is_available is True
