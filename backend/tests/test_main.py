"""
Test for main FastAPI application
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data
    assert "docs" in data


def test_health_endpoint():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "service" in data
    assert "version" in data


def test_items_endpoint():
    """Test items CRUD endpoints"""
    # Create item
    item_data = {"name": "Test Item", "price": 99.99}
    response = client.post("/api/v1/items/", json=item_data)
    assert response.status_code == 201
    created_item = response.json()
    assert created_item["name"] == item_data["name"]
    assert created_item["price"] == item_data["price"]
    assert "id" in created_item

    # Get items
    response = client.get("/api/v1/items/")
    assert response.status_code == 200
    items = response.json()
    assert len(items) > 0


def test_users_endpoint():
    """Test users CRUD endpoints"""
    # Create user
    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "securepassword"
    }
    response = client.post("/api/v1/users/", json=user_data)
    assert response.status_code == 201
    created_user = response.json()
    assert created_user["username"] == user_data["username"]
    assert created_user["email"] == user_data["email"]
    assert "id" in created_user

    # Get users
    response = client.get("/api/v1/users/")
    assert response.status_code == 200
    users = response.json()
    assert len(users) > 0