import pandas as pd


PROPERTIES_FILE_PATH = "data/properties.csv"

REQUIRED_PROPERTY_COLUMNS = {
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


def get_all_properties():
    properties = pd.read_csv(PROPERTIES_FILE_PATH)

    missing_columns = (
        REQUIRED_PROPERTY_COLUMNS - set(properties.columns)
    )

    if missing_columns:
        missing_columns_text = ", ".join(
            sorted(missing_columns)
        )

        raise ValueError(
            f"Properties file is missing required columns: "
            f"{missing_columns_text}"
        )

    return properties