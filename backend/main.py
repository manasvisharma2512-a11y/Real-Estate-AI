
from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import Optional
import pandas as pd


app = FastAPI(
    title="Real Estate AI",
    description="AI-based property recommendation system for tenants",
    version="1.0.0"
)


class TenantPreferences(BaseModel):
    city: str
    monthly_budget: float = Field(gt=0)
    bedrooms: int = Field(ge=1)
    workplace_location: Optional[str] = None
    maximum_workplace_distance_km: Optional[float] = Field(default=None, ge=0)
    preferred_hospital: Optional[str] = None
    maximum_hospital_distance_km: Optional[float] = Field(default=None, ge=0)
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


@app.get("/")
def home():
    return {
        "message": "Real Estate AI backend is running successfully"
    }


@app.post("/tenant/preferences")
def save_tenant_preferences(preferences: TenantPreferences):
    return {
        "message": "Tenant preferences received successfully",
        "preferences": preferences
    }
@app.get("/properties")
def get_properties():
    properties = pd.read_csv("data/properties.csv")
    return properties.to_dict(orient="records")
@app.post("/tenant/recommendations")
def recommend_properties(preferences: TenantPreferences):
    properties = pd.read_csv("data/properties.csv")

    recommendations = []

    for _, property_data in properties.iterrows():
        if property_data["city"].lower() != preferences.city.lower():
            continue
        score = 0
        matched_requirements = []
        missing_requirements = []
        rejection_reasons = []
        warnings = []
        suggested_changes = []
        is_eligible = True


        # Budget score: 30 points
        if property_data["monthly_rent"] <= preferences.monthly_budget:
            score += 30
            matched_requirements.append("The rent is within budget.")
        else:
            missing_requirements.append("The rent is above budget.")
            budget_difference = (
                    property_data["monthly_rent"] - preferences.monthly_budget
            )

            warnings.append(
                f"The rent exceeds the budget by ₹"
                f"{budget_difference:.0f}."
            )

            suggested_changes.append(
                f"Increase the monthly budget by ₹"
                f"{property_data['monthly_rent'] - preferences.monthly_budget:.0f}."
            )

            if preferences.budget_mandatory:
                is_eligible = False
                rejection_reasons.append(
                    "The monthly rent is above the mandatory budget."
                )
                warnings.append(
                    "This property is rejected because staying within budget is mandatory."
                )



        # Bedroom score: 20 points
        if property_data["bedrooms"] >= preferences.bedrooms:
            score += 20
            matched_requirements.append(
                "The property has enough bedrooms."
            )
        else:
            missing_requirements.append(
                "The property does not have enough bedrooms."
            )

            if preferences.bedrooms_mandatory:
                is_eligible = False
                rejection_reasons.append(
                    "The property has fewer bedrooms than required."
                )
                warnings.append(
                    "This property is rejected because the bedroom requirement is mandatory."
                )



        # Workplace distance score: 15 points
        if preferences.maximum_workplace_distance_km is None:
            matched_requirements.append(
                "No maximum workplace distance was specified."
            )
        elif (
                property_data["workplace_distance_km"]
                <= preferences.maximum_workplace_distance_km
        ):
            score += 15
            matched_requirements.append(
                "The property is within the preferred workplace distance."
            )
        else:
            missing_requirements.append(
                "The property is farther from the workplace than preferred."
            )
            workplace_distance_difference = (
                    property_data["workplace_distance_km"]
                    - preferences.maximum_workplace_distance_km
            )

            suggested_changes.append(
                f"Increase the maximum workplace distance by "
                f"{workplace_distance_difference:.1f} km."
            )

            if preferences.workplace_distance_mandatory:
                is_eligible = False

                rejection_reasons.append(
                    "Workplace distance is greater than the mandatory limit."
                )

                warnings.append(
                    "This property is rejected because the workplace-distance limit is mandatory."
                )
        # Hospital distance score: 15 points
        if preferences.maximum_hospital_distance_km is None:
            matched_requirements.append(
                "No maximum hospital distance was specified."
            )
        elif (
                property_data["hospital_distance_km"]
                <= preferences.maximum_hospital_distance_km
        ):
            score += 15
            matched_requirements.append(
                "The property is within the preferred hospital distance."
            )
        else:
            missing_requirements.append(
                "The property is farther from the hospital than preferred."
            )
            hospital_distance_difference = (
                    property_data["hospital_distance_km"]
                    - preferences.maximum_hospital_distance_km
            )

            suggested_changes.append(
                f"Increase the maximum hospital distance by "
                f"{hospital_distance_difference:.1f} km."
            )

            if preferences.hospital_distance_mandatory:
                is_eligible = False
                rejection_reasons.append(
                    "Hospital distance is greater than the mandatory limit."
                )
                warnings.append(
                    "This property is rejected because the hospital-distance limit is mandatory."
                )



        # Furnished score: 5 points
        if not preferences.furnished_required or property_data["furnished"]:
            score += 5
            matched_requirements.append(
                "The furnishing requirement is satisfied."
            )
        else:
            missing_requirements.append(
                "The property is not furnished as required."
            )

            suggested_changes.append(
                "Choose a property where furnishing is not mandatory, "
                "or consider an unfurnished property."
            )

            if preferences.furnished_mandatory:
                is_eligible = False
                rejection_reasons.append(
                    "The property is not furnished as required."
                )
                warnings.append(
                    "This property is rejected because furnishing is mandatory."
                )


        # Parking score: 5 points
        if not preferences.parking_required or property_data["parking"]:
            score += 5
            matched_requirements.append(
                "The parking requirement is satisfied."
            )
        else:
            missing_requirements.append(
                "Parking is not available as required."
            )
            suggested_changes.append(
                "Make parking optional, or choose a property without dedicated parking."
            )

            if preferences.parking_mandatory:
                is_eligible = False
                rejection_reasons.append(
                    "Mandatory parking is not available."
                )
                warnings.append(
                    "This property is rejected because parking is mandatory."
                )


        # Lift score: 5 points
        if not preferences.lift_required or property_data["lift"]:
            score += 5
            matched_requirements.append(
                "The lift requirement is satisfied."
            )
        else:
            missing_requirements.append(
                "A lift is not available as required."
            )
            suggested_changes.append(
                "Make the lift requirement optional, or choose a property without a lift."
            )
            if preferences.lift_mandatory:
                is_eligible = False
                rejection_reasons.append(
                    "A mandatory lift is not available."
                )
                warnings.append(
                    "This property is rejected because a lift is mandatory."
                )


        # Wheelchair access: mandatory if required
        if preferences.wheelchair_access_required:
            if property_data["wheelchair_access"]:
                score += 5
                matched_requirements.append(
                    "The wheelchair-access requirement is satisfied."
                )
            else:
                is_eligible = False
                rejection_reasons.append(
                    "Mandatory wheelchair access is not available."
                )
                missing_requirements.append(
                    "The property does not provide the required wheelchair access."
                )

                suggested_changes.append(
                    "Choose a wheelchair-accessible property, "
                    "or make wheelchair access optional."
                )

                warnings.append(
                    "This property is not eligible because wheelchair access is mandatory."
                )
        else:
            score += 5
            matched_requirements.append(
                "Wheelchair access is not required."
            )

        if not is_eligible:
            recommendation_status = "Rejected"
        elif score >= 85:
            recommendation_status = "Highly Recommended"
        elif score >= 70:
            recommendation_status = "Recommended"
        elif score >= 50:
            recommendation_status = "Consider with Caution"
        else:
            recommendation_status = "Not Recommended"

        property_result = property_data.to_dict()
        property_result["suitability_score"] = score
        property_result["recommendation_status"] = recommendation_status
        property_result["matched_requirements"] = matched_requirements
        property_result["missing_requirements"] = missing_requirements
        property_result["rejection_reasons"] = rejection_reasons
        property_result["suggested_changes"] = suggested_changes
        property_result["failed_mandatory_count"] = len(rejection_reasons)
        property_result["warnings"] = warnings

        recommendations.append(property_result)



    recommendations.sort(
        key=lambda property_item: (
            property_item["recommendation_status"] != "Rejected",
            -property_item["failed_mandatory_count"],
            property_item["suitability_score"]
        ),
        reverse=True
    )
    eligible_properties = [
        property_item
        for property_item in recommendations
        if property_item["recommendation_status"] != "Rejected"
    ]

    rejected_properties = [
        property_item
        for property_item in recommendations
        if property_item["recommendation_status"] == "Rejected"
    ]

    closest_alternatives = sorted(
        rejected_properties,
        key=lambda property_item: (
            property_item["failed_mandatory_count"],
            -property_item["suitability_score"]
        )
    )[:3]

    return {
        "message": "Property recommendations generated successfully",
        "total_properties_checked": len(recommendations),
        "eligible_properties_count": len(eligible_properties),
        "rejected_properties_count": len(rejected_properties),
        "best_matches": eligible_properties[:3],
        "eligible_properties": eligible_properties,
        "closest_alternatives": closest_alternatives,
        "rejected_properties": rejected_properties
    }