from backend.tenant_repository import (
    delete_tenant_search,
    get_tenant_search_history,
    save_tenant_search,
)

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
@router.get("/tenant/search-history")
def get_search_history():
    return {
        "search_history": get_tenant_search_history()
    }
@router.delete("/tenant/search-history/{search_id}")
def delete_search_history_item(search_id: str):
    deleted = delete_tenant_search(search_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Tenant search not found"
        )

    return {
        "message": "Tenant search deleted successfully"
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
        save_tenant_search(preferences.model_dump())
        return recommend_properties(preferences)
    except ValueError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        ) from error
