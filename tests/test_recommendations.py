from unittest.mock import patch

import pandas as pd
from fastapi.testclient import TestClient
from backend.user_repository import (
    create_user,
    get_user_by_email,
)

from backend.main import app

client = TestClient(app)


def test_home_endpoint_is_running():
    response = client.get("/api/v1/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Real Estate AI backend is running successfully"
    }

def test_recommendations_endpoint_returns_success(auth_headers):
    response = client.post(
        "/api/v1/tenant/recommendations",
        headers=auth_headers,
        json={
            "city": "Bengaluru",
            "monthly_budget": 30000,
            "bedrooms": 2,
            "workplace_location": "Whitefield",
            "maximum_workplace_distance_km": 5,
            "preferred_hospital": "Manipal Hospital",
            "maximum_hospital_distance_km": 3,
            "furnished_required": True,
            "parking_required": True,
            "lift_required": True,
            "wheelchair_access_required": False,
            "budget_mandatory": True,
            "bedrooms_mandatory": True,
            "parking_mandatory": True,
            "lift_mandatory": True,
            "furnished_mandatory": True,
            "workplace_distance_mandatory": True,
            "hospital_distance_mandatory": True,
        },
    )

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["total_properties_checked"] == 50
    assert "eligible_properties" in response_data
    assert "rejected_properties" in response_data
    assert "closest_alternatives" in response_data

def test_rejected_property_contains_suggested_changes(auth_headers):
        response = client.post(
            "/api/v1/tenant/recommendations",
            headers=auth_headers,
            json={
                "city": "Bengaluru",
                "monthly_budget": 20000,
                "bedrooms": 2,
                "workplace_location": "Whitefield",
                "maximum_workplace_distance_km": 5,
                "preferred_hospital": "Manipal Hospital",
                "maximum_hospital_distance_km": 3,
                "furnished_required": True,
                "parking_required": True,
                "lift_required": True,
                "wheelchair_access_required": False,
                "budget_mandatory": True,
                "bedrooms_mandatory": True,
                "parking_mandatory": True,
                "lift_mandatory": True,
                "furnished_mandatory": True,
                "workplace_distance_mandatory": True,
                "hospital_distance_mandatory": True,
            },
        )

        assert response.status_code == 200

        response_data = response.json()
        closest_alternative = response_data["closest_alternatives"][0]

        assert closest_alternative["recommendation_status"] == "Rejected"
        assert len(closest_alternative["suggested_changes"]) > 0

def test_hospital_distance_suggestion_is_returned(auth_headers):
            response = client.post(
                "/api/v1/tenant/recommendations",
                headers=auth_headers,
                json={
                    "city": "Bengaluru",
                    "monthly_budget": 40000,
                    "bedrooms": 2,
                    "workplace_location": "Whitefield",
                    "maximum_workplace_distance_km": 20,
                    "preferred_hospital": "Manipal Hospital",
                    "maximum_hospital_distance_km": 1,
                    "furnished_required": False,
                    "parking_required": False,
                    "lift_required": False,
                    "wheelchair_access_required": False,
                    "budget_mandatory": True,
                    "bedrooms_mandatory": True,
                    "parking_mandatory": False,
                    "lift_mandatory": False,
                    "furnished_mandatory": False,
                    "workplace_distance_mandatory": False,
                    "hospital_distance_mandatory": True,
                },
            )

            assert response.status_code == 200

            response_data = response.json()

            hospital_distance_rejections = [
                property_item
                for property_item in response_data["rejected_properties"]
                if any(
                    "hospital distance" in suggestion.lower()
                    for suggestion in property_item["suggested_changes"]
                )
            ]

            assert hospital_distance_rejections


def test_furnishing_suggestion_is_returned(auth_headers):
    response = client.post(
        "/api/v1/tenant/recommendations",
        headers=auth_headers,
        json={
            "city": "Bengaluru",
            "monthly_budget": 30000,
            "bedrooms": 2,
            "workplace_location": "Whitefield",
            "maximum_workplace_distance_km": 20,
            "preferred_hospital": "Manipal Hospital",
            "maximum_hospital_distance_km": 10,
            "furnished_required": True,
            "parking_required": False,
            "lift_required": False,
            "wheelchair_access_required": False,
            "budget_mandatory": True,
            "bedrooms_mandatory": True,
            "parking_mandatory": False,
            "lift_mandatory": False,
            "furnished_mandatory": True,
            "workplace_distance_mandatory": False,
            "hospital_distance_mandatory": False,
        },
    )

    assert response.status_code == 200

    response_data = response.json()

    city_comfort_homes = next(
        property_item
        for property_item in response_data["rejected_properties"]
        if property_item["property_name"] == "City Comfort Homes"
    )

    assert any(
        "furnishing" in suggestion.lower()
        or "unfurnished" in suggestion.lower()
        for suggestion in city_comfort_homes["suggested_changes"]
    )

def test_parking_suggestion_is_returned(auth_headers):
        response = client.post(
            "/api/v1/tenant/recommendations",
            headers=auth_headers,
            json={
                "city": "Bengaluru",
                "monthly_budget": 40000,
                "bedrooms": 2,
                "workplace_location": "Whitefield",
                "maximum_workplace_distance_km": 20,
                "preferred_hospital": "Manipal Hospital",
                "maximum_hospital_distance_km": 10,
                "furnished_required": False,
                "parking_required": True,
                "lift_required": False,
                "wheelchair_access_required": False,
                "budget_mandatory": True,
                "bedrooms_mandatory": True,
                "parking_mandatory": True,
                "lift_mandatory": False,
                "furnished_mandatory": False,
                "workplace_distance_mandatory": False,
                "hospital_distance_mandatory": False,
            },
        )

        assert response.status_code == 200

        response_data = response.json()

        peaceful_heights = next(
            property_item
            for property_item in response_data["rejected_properties"]
            if property_item["property_name"] == "Peaceful Heights"
        )

        assert any(
            "parking" in suggestion.lower()
            for suggestion in peaceful_heights["suggested_changes"]
      )
def test_wheelchair_access_suggestion_is_returned(auth_headers):
    response = client.post(
        "/api/v1/tenant/recommendations",
        headers=auth_headers,
        json={
            "city": "Bengaluru",
            "monthly_budget": 40000,
            "bedrooms": 2,
            "workplace_location": "Whitefield",
            "maximum_workplace_distance_km": 20,
            "preferred_hospital": "Manipal Hospital",
            "maximum_hospital_distance_km": 10,
            "furnished_required": False,
            "parking_required": False,
            "lift_required": False,
            "wheelchair_access_required": True,
            "budget_mandatory": True,
            "bedrooms_mandatory": True,
            "parking_mandatory": False,
            "lift_mandatory": False,
            "furnished_mandatory": False,
            "workplace_distance_mandatory": False,
            "hospital_distance_mandatory": False,
        },
    )

    assert response.status_code == 200

    response_data = response.json()

    rejected_property = response_data["rejected_properties"][0]

    assert any(
        "wheelchair" in suggestion.lower()
        for suggestion in rejected_property["suggested_changes"]
    )
def test_lift_suggestion_is_returned(auth_headers):
    test_properties = pd.DataFrame(
        [
            {
                "property_id": 99,
                "property_name": "Test No Lift Home",
                "property_type": "Apartment",
                "city": "Bengaluru",
                "locality": "Test Area",
                "monthly_rent": 25000,
                "bedrooms": 2,
                "bathrooms": 2,
                "area_sqft": 1100,
                "workplace_distance_km": 5,
                "hospital_distance_km": 3,
                "furnished": True,
                "parking": True,
                "lift": False,
                "wheelchair_access": True,
                "security": True,
                "power_backup": True,
                "gym": False,
                "swimming_pool": False,
                "balcony": True,
                "pet_friendly": True,
            }
        ]
    )

    with patch(
            "backend.recommendation_service.get_all_properties",
            return_value=test_properties
    ):

        response = client.post(
            "/api/v1/tenant/recommendations",
            headers=auth_headers,
            json={
                "city": "Bengaluru",
                "monthly_budget": 40000,
                "bedrooms": 2,
                "workplace_location": "Whitefield",
                "maximum_workplace_distance_km": 20,
                "preferred_hospital": "Manipal Hospital",
                "maximum_hospital_distance_km": 10,
                "furnished_required": False,
                "parking_required": False,
                "lift_required": True,
                "wheelchair_access_required": False,
                "budget_mandatory": True,
                "bedrooms_mandatory": True,
                "parking_mandatory": False,
                "lift_mandatory": True,
                "furnished_mandatory": False,
                "workplace_distance_mandatory": False,
                "hospital_distance_mandatory": False,
            },
        )

    assert response.status_code == 200

    response_data = response.json()
    rejected_property = response_data["rejected_properties"][0]

    assert any(
        "lift" in suggestion.lower()
        for suggestion in rejected_property["suggested_changes"]
    )
def test_recommendations_endpoint_returns_clear_error_for_invalid_csv(auth_headers):
    with patch(
        "backend.recommendation_service.get_all_properties",
        side_effect=ValueError(
            "Properties file is missing required columns: monthly_rent"
        )
    ):
        response = client.post(
            "/api/v1/tenant/recommendations",
            headers=auth_headers,
            json={
                "city": "Bengaluru",
                "monthly_budget": 30000,
                "bedrooms": 2,
                "workplace_location": "Whitefield",
                "maximum_workplace_distance_km": 10,
                "preferred_hospital": "Manipal Hospital",
                "maximum_hospital_distance_km": 5,
                "furnished_required": False,
                "parking_required": False,
                "lift_required": False,
                "wheelchair_access_required": False,
                "budget_mandatory": True,
                "bedrooms_mandatory": True,
                "parking_mandatory": False,
                "lift_mandatory": False,
                "furnished_mandatory": False,
                "workplace_distance_mandatory": False,
                "hospital_distance_mandatory": False
            }
        )

    assert response.status_code == 500
    assert "missing required columns" in response.json()["detail"].lower()

def test_tenant_search_history_endpoint_returns_saved_searches():
    client.post(
        "/api/v1/users/register",
        json={
            "email": "historyuser@example.com",
            "password": "securepass123"
        }
    )

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "historyuser@example.com",
            "password": "securepass123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/tenant/search-history",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200

    response_data = response.json()

    assert "search_history" in response_data
def test_saved_search_contains_id_and_timestamp():
    client.post(
        "/api/v1/users/register",
        json={
            "email": "historytimestamp@example.com",
            "password": "securepass123"
        }
    )

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "historytimestamp@example.com",
            "password": "securepass123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.post(
        "/api/v1/tenant/recommendations",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "city": "Bengaluru",
            "monthly_budget": 30000,
            "bedrooms": 2,
            "workplace_location": "Whitefield",
            "maximum_workplace_distance_km": 5,
            "preferred_hospital": "Manipal Hospital",
            "maximum_hospital_distance_km": 3,
            "furnished_required": True,
            "parking_required": True,
            "lift_required": True,
            "wheelchair_access_required": False,
            "budget_mandatory": True,
            "bedrooms_mandatory": True,
            "parking_mandatory": True,
            "lift_mandatory": True,
            "furnished_mandatory": True,
            "workplace_distance_mandatory": True,
            "hospital_distance_mandatory": True
        }
    )

    assert response.status_code == 200

    history_response = client.get(
        "/api/v1/tenant/search-history",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert history_response.status_code == 200

    search_history = history_response.json()["search_history"]
    latest_search = search_history[-1]

    assert "search_id" in latest_search
    assert "created_at" in latest_search
def test_delete_tenant_search_history_item():
    client.post(
        "/api/v1/users/register",
        json={
            "email": "deletehistory@example.com",
            "password": "securepass123"
        }
    )

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "deletehistory@example.com",
            "password": "securepass123"
        }
    )

    token = login_response.json()["access_token"]

    create_response = client.post(
        "/api/v1/tenant/recommendations",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "city": "Bengaluru",
            "monthly_budget": 30000,
            "bedrooms": 2,
            "workplace_location": "Whitefield",
            "maximum_workplace_distance_km": 5,
            "preferred_hospital": "Manipal Hospital",
            "maximum_hospital_distance_km": 3,
            "furnished_required": True,
            "parking_required": True,
            "lift_required": True,
            "wheelchair_access_required": False,
            "budget_mandatory": True,
            "bedrooms_mandatory": True,
            "parking_mandatory": True,
            "lift_mandatory": True,
            "furnished_mandatory": True,
            "workplace_distance_mandatory": True,
            "hospital_distance_mandatory": True
        }
    )

    assert create_response.status_code == 200

    history_response = client.get(
        "/api/v1/tenant/search-history",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    search_history = history_response.json()["search_history"]
    latest_search = search_history[-1]
    search_id = latest_search["search_id"]

    delete_response = client.delete(
        f"/api/v1/tenant/search-history/{search_id}",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert delete_response.status_code == 200
    assert delete_response.json()["message"] == (
        "Tenant search deleted successfully"
    )
def test_add_property_to_favorites():
    client.post(
        "/api/v1/users/register",
        json={
            "email": "favoriteuser@example.com",
            "password": "securepass123"
        }
    )

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "favoriteuser@example.com",
            "password": "securepass123"
        }
    )

    token = login_response.json()["access_token"]

    response = client.post(
        "/api/v1/tenant/favorites/1",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code in (200, 409)

def test_remove_property_from_favorites():
    client.post(
        "/api/v1/users/register",
        json={
            "email": "removefavorite@example.com",
            "password": "securepass123"
        }
    )

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "removefavorite@example.com",
            "password": "securepass123"
        }
    )

    token = login_response.json()["access_token"]

    client.post(
        "/api/v1/tenant/favorites/2",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    response = client.delete(
        "/api/v1/tenant/favorites/2",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == (
        "Property removed from favorites successfully"
    )


def test_get_user_by_email():
    create_user(
        email="lookup@example.com",
        password_hash="hashed-password"
    )

    user = get_user_by_email("lookup@example.com")

    assert user is not None
    assert user["email"] == "lookup@example.com"
    assert user["password_hash"] == "hashed-password"

def test_create_user():
    user_id = create_user(
        email="testuser@example.com",
        password_hash="hashed-password"
    )

    assert user_id is not None



def test_user_registration():
    response = client.post(
        "/api/v1/users/register",
        json={
            "email": "newuser@example.com",
            "password": "securepass123"
        }
    )

    assert response.status_code == 200

    response_data = response.json()

    assert response_data["message"] == "User registered successfully"
    assert response_data["email"] == "newuser@example.com"
    assert response_data["user_id"] is not None

def test_user_login():
    register_response = client.post(
        "/api/v1/users/register",
        json={
            "email": "loginuser@example.com",
            "password": "securepass123"
        }
    )

    assert register_response.status_code == 200

    login_response = client.post(
        "/api/v1/users/login",
        json={
            "email": "loginuser@example.com",
            "password": "securepass123"
        }
    )

    assert login_response.status_code == 200

    response_data = login_response.json()

    assert response_data["message"] == "Login successful"
    assert response_data["email"] == "loginuser@example.com"
    assert response_data["user_id"] is not None
    assert "access_token" in response_data
    assert response_data["token_type"] == "bearer"

def test_favorites_requires_authentication():
    response = client.get(
        "/api/v1/tenant/favorites"
    )

    assert response.status_code == 401