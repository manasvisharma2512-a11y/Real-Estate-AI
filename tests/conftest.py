import pytest
from fastapi.testclient import TestClient

import backend.database as database
from backend.main import app


@pytest.fixture(autouse=True)
def use_temporary_database(tmp_path):
    database.DATABASE_FILE = tmp_path / "test_real_estate.db"

    database.initialize_database()

    yield


@pytest.fixture
def auth_headers():
    client = TestClient(app)

    client.post(
        "/api/v1/users/register",
        json={
            "email": "testauth@example.com",
            "password": "securepass123",
        },
    )

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "testauth@example.com",
            "password": "securepass123",
        },
    )

    token = login_response.json()["access_token"]

    return {
        "Authorization": f"Bearer {token}"
    }
