"""Test value objects"""

import pytest

from src.domain.value_objects import Email, Money


class TestEmail:
    """Test Email value object"""

    def test_valid_email(self) -> None:
        """Test creating a valid email"""
        email = Email("test@example.com")
        assert str(email) == "test@example.com"

    def test_invalid_email(self) -> None:
        """Test creating an invalid email raises error"""
        with pytest.raises(ValueError):
            Email("invalid-email")

    def test_email_immutability(self) -> None:
        """Test that email is immutable"""
        email = Email("test@example.com")
        with pytest.raises(Exception):  # dataclass frozen error
            email.value = "new@example.com"  # type: ignore


class TestMoney:
    """Test Money value object"""

    def test_create_money(self) -> None:
        """Test creating money"""
        money = Money(100.0, "USD")
        assert money.amount == 100.0
        assert money.currency == "USD"

    def test_negative_amount(self) -> None:
        """Test negative amount raises error"""
        with pytest.raises(ValueError):
            Money(-100.0, "USD")

    def test_add_money(self) -> None:
        """Test adding money"""
        money1 = Money(100.0, "USD")
        money2 = Money(50.0, "USD")

        result = money1.add(money2)

        assert result == Money(150.0, "USD")

    def test_add_different_currency(self) -> None:
        """Test adding money with different currency raises error"""
        money1 = Money(100.0, "USD")
        money2 = Money(50.0, "EUR")

        with pytest.raises(ValueError):
            money1.add(money2)

    def test_subtract_money(self) -> None:
        """Test subtracting money"""
        money1 = Money(100.0, "USD")
        money2 = Money(50.0, "USD")

        result = money1.subtract(money2)

        assert result == Money(50.0, "USD")

    def test_subtract_resulting_negative(self) -> None:
        """Test subtracting resulting in negative raises error"""
        money1 = Money(50.0, "USD")
        money2 = Money(100.0, "USD")

        with pytest.raises(ValueError):
            money1.subtract(money2)

    def test_multiply_money(self) -> None:
        """Test multiplying money"""
        money = Money(100.0, "USD")

        result = money.multiply(2.0)

        assert result == Money(200.0, "USD")

    def test_compare_money(self) -> None:
        """Test comparing money"""
        money1 = Money(100.0, "USD")
        money2 = Money(50.0, "USD")

        assert money1 > money2
        assert money2 < money1

    def test_money_zero(self) -> None:
        """Test creating zero money"""
        money = Money.zero("USD")
        assert money == Money(0.0, "USD")
