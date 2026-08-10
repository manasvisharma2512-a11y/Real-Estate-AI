from fastapi import APIRouter, HTTPException

from backend.models import (
    Property,
    RecommendationResponse,
    TenantPreferences,
)
from backend.property_repository import get_all_properties
from backend.recommendation_service import recommend_properties


router = APIRouter(prefix="/api/v1")


@router.get("/")
def home():
    return {
        "message": "Real Estate AI backend is running successfully"
    }


@router.post("/tenant/preferences")
def save_tenant_preferences(preferences: TenantPreferences):
    return {
        "message": "Tenant preferences received successfully",
        "preferences": preferences
    }


@router.get(
    "/properties",
    response_model=list[Property]
)
def get_properties():
    try:
        properties = get_all_properties()
        return properties.to_dict(orient="records")
    except ValueError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        ) from error


@router.post(
    "/tenant/recommendations",
    response_model=RecommendationResponse
)
def get_property_recommendations(preferences: TenantPreferences):
    try:
        return recommend_properties(preferences)
    except ValueError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        ) from error
