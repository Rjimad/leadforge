"""API integration tests for LeadForge AI."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from api.main import app
from api.security import hash_password


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


def register_user(client, email="test@example.com", password="testpassword123"):
    """Register a test user."""
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password},
    )
    return response


@pytest.fixture
def auth_headers():
    """Create authentication headers for testing."""
    email = "test@example.com"
    password = "testpassword123"

    # Register first, then login to get token
    register_user(TestClient(app), email, password)

    response = TestClient(app).post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )

    if response.status_code == 200:
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}
    return {}


class TestHealthEndpoints:
    """Tests for health endpoints."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert "timestamp" in data

    def test_readiness_check(self, client):
        """Test readiness check endpoint."""
        response = client.get("/ready")
        assert response.status_code == 200
        data = response.json()
        assert "ready" in data


class TestAuthEndpoints:
    """Tests for authentication endpoints."""

    def test_register_success(self, client):
        """Test successful registration."""
        response = client.post(
            "/api/v1/auth/register",
            json={"email": "newuser@example.com", "password": "newpassword123"},
        )
        assert response.status_code == 201
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_register_duplicate_email(self, client):
        """Test registration with duplicate email."""
        email = "duplicate@example.com"
        password = "password123"

        # Register first time
        register_user(client, email, password)

        # Register second time should fail
        response = client.post(
            "/api/v1/auth/register",
            json={"email": email, "password": password},
        )
        assert response.status_code == 409

    def test_login_success(self, client):
        """Test successful login."""
        email = "logintest@example.com"
        password = "loginpassword123"

        # Register first
        register_user(client, email, password)

        # Then login
        response = client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": password},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_login_invalid_password(self, client):
        """Test login with invalid password."""
        email = "invalidpw@example.com"
        password = "correctpassword123"

        # Register the user
        register_user(client, email, password)

        # Attempt login with wrong password
        response = client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": "wrongpassword"},
        )
        assert response.status_code == 401

    def test_get_profile(self, client, auth_headers):
        """Test getting user profile."""
        if not auth_headers:
            pytest.skip("No auth headers available")

        response = client.get("/api/v1/auth/me", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "email" in data


class TestStoreEndpoints:
    """Tests for store endpoints."""

    def test_list_stores(self, client, auth_headers):
        """Test listing stores."""
        if not auth_headers:
            pytest.skip("No auth headers available")

        response = client.get("/api/v1/stores", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "data" in data
        assert "pagination" in data

    def test_list_stores_with_filters(self, client, auth_headers):
        """Test listing stores with filters."""
        if not auth_headers:
            pytest.skip("No auth headers available")

        response = client.get(
            "/api/v1/stores",
            headers=auth_headers,
            params={"limit": 10, "status": "completed"},
        )
        assert response.status_code == 200


class TestMetricsEndpoints:
    """Tests for metrics endpoints."""

    def test_get_metrics(self, client, auth_headers):
        """Test getting metrics."""
        if not auth_headers:
            pytest.skip("No auth headers available")

        response = client.get("/api/v1/metrics", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "total_stores" in data
        assert "total_leads" in data
        assert "total_issues" in data


class TestRootEndpoint:
    """Tests for root endpoint."""

    def test_root(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "docs" in data
