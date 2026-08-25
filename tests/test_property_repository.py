from backend.property_repository import get_all_properties
from fastapi.testclient import TestClient
from unittest.mock import patch

import pandas as pd
import pytest

from backend.main import app


client = TestClient(app)


def test_get_all_properties_returns_expected_columns():
    properties = get_all_properties()

    expected_columns = {
        "property_id",
        "property_name",
        "property_type",
        "city",
        "locality",
        "monthly_rent",
        "bedrooms",
        "bathrooms",
        "area_sqft",
        "workplace_distance_km",
        "hospital_distance_km",
        "furnished",
        "parking",
        "lift",
        "wheelchair_access",
        "security",
        "power_backup",
        "gym",
        "swimming_pool",
        "balcony",
        "pet_friendly",
    }

    assert not properties.empty
    assert expected_columns.issubset(set(properties.columns))


def test_properties_endpoint_returns_property_list():
    response = client.get("/api/v1/properties")

    assert response.status_code == 200

    response_data = response.json()

    # Dataset now contains 50 sample properties.
    assert len(response_data) == 50

    first_property = response_data[0]

    assert first_property["property_name"]
    assert "property_type" in first_property
    assert "monthly_rent" in first_property
    assert "area_sqft" in first_property
    assert "wheelchair_access" in first_property
    assert "security" in first_property
    assert "power_backup" in first_property
    assert "gym" in first_property
    assert "swimming_pool" in first_property
    assert "balcony" in first_property
    assert "pet_friendly" in first_property


def test_get_all_properties_raises_error_when_column_is_missing():
    invalid_properties = pd.DataFrame(
        [
            {
                "property_id": 1,
                "property_name": "Test Property",
                "city": "Bengaluru",
            }
        ]
    )

    with patch(
        "backend.property_repository.pd.read_csv",
        return_value=invalid_properties
    ):
        with pytest.raises(ValueError) as error:
            get_all_properties()

    assert "missing required columns" in str(error.value).lower()


def test_properties_endpoint_returns_clear_error_for_invalid_csv():
    invalid_properties = pd.DataFrame(
        [
            {
                "property_id": 1,
                "property_name": "Test Property",
                "city": "Bengaluru",
            }
        ]
    )

    with patch(
        "backend.property_repository.pd.read_csv",
        return_value=invalid_properties
    ):
        response = client.get("/api/v1/properties")

    assert response.status_code == 500
    assert "missing required columns" in response.json()["detail"].lower()
