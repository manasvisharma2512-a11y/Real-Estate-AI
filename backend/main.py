from fastapi import FastAPI, HTTPException

from backend.property_repository import get_all_properties

from backend.models import Property, RecommendationResponse, TenantPreferences
from backend.recommendation_service import recommend_properties


app = FastAPI(
    title="Real Estate AI",
    description="AI-based property recommendation system for tenants",
    version="1.0.0",
)


@app.get("/")
def home():
    return {
        "message": "Real Estate AI backend is running successfully"
    }


@app.post("/tenant/preferences")
def save_tenant_preferences(preferences: TenantPreferences):
    return {
        "message": "Tenant preferences received successfully",
        "preferences": preferences,
    }


@app.get(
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

@app.post(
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




