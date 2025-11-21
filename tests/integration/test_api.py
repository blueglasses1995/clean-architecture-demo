"""Test API endpoints"""

import pytest
from fastapi.testclient import TestClient


class TestUserAPI:
    """Test User API endpoints"""

    def test_create_user(self, client: TestClient) -> None:
        """Test creating a user via API"""
        response = client.post(
            "/api/v1/users",
            json={
                "email": "test@example.com",
                "name": "Test User",
                "password": "password123",
                "is_superuser": False,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["email"] == "test@example.com"
        assert data["name"] == "Test User"
        assert data["is_active"] is True
        assert "id" in data

    def test_create_duplicate_user(self, client: TestClient) -> None:
        """Test creating a duplicate user returns 409"""
        # Create first user
        client.post(
            "/api/v1/users",
            json={
                "email": "test@example.com",
                "name": "Test User",
                "password": "password123",
            },
        )

        # Try to create duplicate
        response = client.post(
            "/api/v1/users",
            json={
                "email": "test@example.com",
                "name": "Test User 2",
                "password": "password123",
            },
        )

        assert response.status_code == 409

    def test_get_user(self, client: TestClient) -> None:
        """Test getting a user via API"""
        # Create user
        create_response = client.post(
            "/api/v1/users",
            json={
                "email": "test@example.com",
                "name": "Test User",
                "password": "password123",
            },
        )
        user_id = create_response.json()["id"]

        # Get user
        response = client.get(f"/api/v1/users/{user_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == user_id
        assert data["email"] == "test@example.com"

    def test_get_nonexistent_user(self, client: TestClient) -> None:
        """Test getting a non-existent user returns 404"""
        response = client.get("/api/v1/users/00000000-0000-0000-0000-000000000000")

        assert response.status_code == 404

    def test_list_users(self, client: TestClient) -> None:
        """Test listing users via API"""
        # Create users
        for i in range(3):
            client.post(
                "/api/v1/users",
                json={
                    "email": f"test{i}@example.com",
                    "name": f"Test User {i}",
                    "password": "password123",
                },
            )

        # List users
        response = client.get("/api/v1/users")

        assert response.status_code == 200
        data = response.json()
        assert len(data["users"]) == 3
        assert data["total"] == 3


class TestProductAPI:
    """Test Product API endpoints"""

    def test_create_product(self, client: TestClient) -> None:
        """Test creating a product via API"""
        response = client.post(
            "/api/v1/products",
            json={
                "name": "Test Product",
                "description": "Test Description",
                "price": 100.0,
                "currency": "USD",
                "stock": 10,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["name"] == "Test Product"
        assert data["description"] == "Test Description"
        assert data["price"]["amount"] == 100.0
        assert data["price"]["currency"] == "USD"
        assert data["stock"] == 10
        assert "id" in data

    def test_get_product(self, client: TestClient) -> None:
        """Test getting a product via API"""
        # Create product
        create_response = client.post(
            "/api/v1/products",
            json={
                "name": "Test Product",
                "description": "Test Description",
                "price": 100.0,
                "currency": "USD",
                "stock": 10,
            },
        )
        product_id = create_response.json()["id"]

        # Get product
        response = client.get(f"/api/v1/products/{product_id}")

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == product_id
        assert data["name"] == "Test Product"

    def test_list_products(self, client: TestClient) -> None:
        """Test listing products via API"""
        # Create products
        for i in range(3):
            client.post(
                "/api/v1/products",
                json={
                    "name": f"Test Product {i}",
                    "description": f"Test Description {i}",
                    "price": 100.0 + i * 10,
                    "currency": "USD",
                    "stock": 10 + i,
                },
            )

        # List products
        response = client.get("/api/v1/products")

        assert response.status_code == 200
        data = response.json()
        assert len(data["products"]) == 3
        assert data["total"] == 3

    def test_add_stock(self, client: TestClient) -> None:
        """Test adding stock to a product via API"""
        # Create product
        create_response = client.post(
            "/api/v1/products",
            json={
                "name": "Test Product",
                "description": "Test Description",
                "price": 100.0,
                "currency": "USD",
                "stock": 10,
            },
        )
        product_id = create_response.json()["id"]

        # Add stock
        response = client.post(
            f"/api/v1/products/{product_id}/stock/add",
            json={"quantity": 5},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["stock"] == 15

    def test_reduce_stock(self, client: TestClient) -> None:
        """Test reducing stock from a product via API"""
        # Create product
        create_response = client.post(
            "/api/v1/products",
            json={
                "name": "Test Product",
                "description": "Test Description",
                "price": 100.0,
                "currency": "USD",
                "stock": 10,
            },
        )
        product_id = create_response.json()["id"]

        # Reduce stock
        response = client.post(
            f"/api/v1/products/{product_id}/stock/reduce",
            json={"quantity": 5},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["stock"] == 5
