from backend.property_repository import get_all_properties
from fastapi.testclient import TestClient

from backend.main import app
client = TestClient(app)

def test_get_all_properties_returns_expected_columns():
    properties = get_all_properties()

    expected_columns = {
        "property_id",
        "property_name",
        "city",
        "locality",
        "monthly_rent",
        "bedrooms",
        "bathrooms",
        "workplace_distance_km",
        "hospital_distance_km",
        "furnished",
        "parking",
        "lift",
        "wheelchair_access",
    }

    assert not properties.empty
    assert expected_columns.issubset(set(properties.columns))

def test_properties_endpoint_returns_property_list():
    response = client.get("/properties")

    assert response.status_code == 200

    response_data = response.json()

    assert len(response_data) == 5
    assert response_data[0]["property_name"]
    assert "monthly_rent" in response_data[0]
    assert "wheelchair_access" in response_data[0]
