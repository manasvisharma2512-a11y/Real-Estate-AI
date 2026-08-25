from typing import Optional

from pydantic import BaseModel, Field


class TenantPreferences(BaseModel):
    city: str
    monthly_budget: float = Field(gt=0)
    bedrooms: int = Field(ge=1)

    workplace_location: Optional[str] = None
    maximum_workplace_distance_km: Optional[float] = Field(
        default=None,
        ge=0
    )

    preferred_hospital: Optional[str] = None
    maximum_hospital_distance_km: Optional[float] = Field(
        default=None,
        ge=0
    )

    furnished_required: bool = False
    parking_required: bool = False
    lift_required: bool = False
    wheelchair_access_required: bool = False

    budget_mandatory: bool = True
    bedrooms_mandatory: bool = True
    parking_mandatory: bool = False
    lift_mandatory: bool = False
    furnished_mandatory: bool = False
    workplace_distance_mandatory: bool = False
    hospital_distance_mandatory: bool = False


class PropertyRecommendation(BaseModel):
    property_id: int
    property_name: str
    property_type: str
    city: str
    locality: str
    monthly_rent: float
    bedrooms: int
    bathrooms: int
    area_sqft: int

    workplace_distance_km: float
    hospital_distance_km: float

    furnished: bool
    parking: bool
    lift: bool
    wheelchair_access: bool

    security: bool
    power_backup: bool
    gym: bool
    swimming_pool: bool
    balcony: bool
    pet_friendly: bool

    suitability_score: int
    recommendation_status: str
    matched_requirements: list[str]
    missing_requirements: list[str]
    rejection_reasons: list[str]
    suggested_changes: list[str]
    failed_mandatory_count: int
    warnings: list[str]


class RecommendationResponse(BaseModel):
    message: str
    total_properties_checked: int
    eligible_properties_count: int
    rejected_properties_count: int
    best_matches: list[PropertyRecommendation]
    eligible_properties: list[PropertyRecommendation]
    closest_alternatives: list[PropertyRecommendation]
    rejected_properties: list[PropertyRecommendation]


class Property(BaseModel):
    property_id: int
    property_name: str
    property_type: str
    city: str
    locality: str
    monthly_rent: float
    bedrooms: int
    bathrooms: int
    area_sqft: int

    workplace_distance_km: float
    hospital_distance_km: float

    furnished: bool
    parking: bool
    lift: bool
    wheelchair_access: bool

    security: bool
    power_backup: bool
    gym: bool
    swimming_pool: bool
    balcony: bool
    pet_friendly: bool


class UserRegistration(BaseModel):
    email: str
    password: str = Field(min_length=8)


class UserLogin(BaseModel):
    email: str
    password: str

class AIAssistantRequest(BaseModel):
    message: str = Field(min_length=1)


class AIAssistantResponse(BaseModel):
    answer: str
    parsed_preferences: dict
    retrieved_properties: list[dict]