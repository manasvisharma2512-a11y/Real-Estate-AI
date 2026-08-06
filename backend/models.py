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
