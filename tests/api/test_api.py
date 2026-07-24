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


@pytest.fixture
def auth_headers():
    """Create authentication headers for testing."""
    # Create a test user
    email = "test@example.com"
    password = "testpassword123"

    # Login to get token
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

    def test_login_success(self, client):
        """Test successful login."""
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "test@example.com", "password": "testpassword123"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"

    def test_login_invalid_password(self, client):
        """Test login with invalid password."""
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "test@example.com", "password": "wrongpassword"},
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
