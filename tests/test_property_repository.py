from backend.property_repository import get_all_properties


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