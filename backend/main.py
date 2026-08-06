from fastapi import FastAPI
import pandas as pd

from backend.models import TenantPreferences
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


@app.get("/properties")
def get_properties():
    properties = pd.read_csv("data/properties.csv")
    return properties.to_dict(orient="records")


@app.post("/tenant/recommendations")
def get_property_recommendations(preferences: TenantPreferences):
    return recommend_properties(preferences)

