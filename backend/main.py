from fastapi import FastAPI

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
    properties = get_all_properties()
    return properties.to_dict(orient="records")

@app.post(
    "/tenant/recommendations",
    response_model=RecommendationResponse
)
def get_property_recommendations(preferences: TenantPreferences):
    return recommend_properties(preferences)


