from backend.models import TenantPreferences
from backend.property_repository import get_all_properties


def recommend_properties(preferences: TenantPreferences):
    properties = get_all_properties()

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
            matched_requirements.append(
                "The rent is within budget."
            )
        else:
            missing_requirements.append(
                "The rent is above budget."
            )

            budget_difference = (
                property_data["monthly_rent"]
                - preferences.monthly_budget
            )

            warnings.append(
                f"The rent exceeds the budget by ₹"
                f"{budget_difference:.0f}."
            )

            suggested_changes.append(
                f"Increase the monthly budget by ₹"
                f"{budget_difference:.0f}."
            )

            if preferences.budget_mandatory:
                is_eligible = False

                rejection_reasons.append(
                    "The monthly rent is above the mandatory budget."
                )

                warnings.append(
                    "This property is rejected because staying "
                    "within budget is mandatory."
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
                    "This property is rejected because the bedroom "
                    "requirement is mandatory."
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
                    "This property is rejected because the "
                    "workplace-distance limit is mandatory."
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
                    "This property is rejected because the "
                    "hospital-distance limit is mandatory."
                )

        # Furnished score: 5 points
        if (
            not preferences.furnished_required
            or property_data["furnished"]
        ):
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
        if (
            not preferences.parking_required
            or property_data["parking"]
        ):
            score += 5

            matched_requirements.append(
                "The parking requirement is satisfied."
            )
        else:
            missing_requirements.append(
                "Parking is not available as required."
            )

            suggested_changes.append(
                "Make parking optional, or choose a property "
                "without dedicated parking."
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
        if (
            not preferences.lift_required
            or property_data["lift"]
        ):
            score += 5

            matched_requirements.append(
                "The lift requirement is satisfied."
            )
        else:
            missing_requirements.append(
                "A lift is not available as required."
            )

            suggested_changes.append(
                "Make the lift requirement optional, "
                "or choose a property without a lift."
            )

            if preferences.lift_mandatory:
                is_eligible = False

                rejection_reasons.append(
                    "A mandatory lift is not available."
                )

                warnings.append(
                    "This property is rejected because a lift is mandatory."
                )

        # Wheelchair access: 5 points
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
                    "The property does not provide the "
                    "required wheelchair access."
                )

                suggested_changes.append(
                    "Choose a wheelchair-accessible property, "
                    "or make wheelchair access optional."
                )

                warnings.append(
                    "This property is not eligible because "
                    "wheelchair access is mandatory."
                )
        else:
            score += 5

            matched_requirements.append(
                "Wheelchair access is not required."
            )

        # Recommendation status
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

        # Convert the row to a normal Python dictionary.
        # This automatically includes the new property fields from properties.csv.
        property_result = property_data.to_dict()

        # Normalize fields used by the response models.
        property_result["property_id"] = int(property_result["property_id"])
        property_result["bedrooms"] = int(property_result["bedrooms"])
        property_result["bathrooms"] = int(property_result["bathrooms"])
        property_result["area_sqft"] = int(property_result["area_sqft"])
        property_result["monthly_rent"] = float(property_result["monthly_rent"])
        property_result["workplace_distance_km"] = float(
            property_result["workplace_distance_km"]
        )
        property_result["hospital_distance_km"] = float(
            property_result["hospital_distance_km"]
        )

        boolean_fields = [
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
        ]

        for field_name in boolean_fields:
            property_result[field_name] = bool(property_result[field_name])

        property_result["suitability_score"] = score
        property_result["recommendation_status"] = recommendation_status
        property_result["matched_requirements"] = matched_requirements
        property_result["missing_requirements"] = missing_requirements
        property_result["rejection_reasons"] = rejection_reasons
        property_result["suggested_changes"] = suggested_changes
        property_result["failed_mandatory_count"] = len(
            rejection_reasons
        )
        property_result["warnings"] = warnings

        recommendations.append(property_result)

    recommendations.sort(
        key=lambda property_item: (
            property_item["recommendation_status"] != "Rejected",
            -property_item["failed_mandatory_count"],
            property_item["suitability_score"],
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

    # Closest alternatives
    alternative_candidates = []

    for property_item in rejected_properties:
        # Never compromise on wheelchair access
        # when the user explicitly requires it.
        if (
            preferences.wheelchair_access_required
            and not property_item["wheelchair_access"]
        ):
            continue

        # Never compromise on mandatory lift.
        if (
            preferences.lift_mandatory
            and not property_item["lift"]
        ):
            continue

        # Never compromise on mandatory parking.
        if (
            preferences.parking_mandatory
            and not property_item["parking"]
        ):
            continue

        # Never compromise on mandatory furnishing.
        if (
            preferences.furnished_mandatory
            and not property_item["furnished"]
        ):
            continue

        # Never compromise on mandatory bedroom count.
        if (
            preferences.bedrooms_mandatory
            and property_item["bedrooms"] < preferences.bedrooms
        ):
            continue

        # Never compromise on mandatory workplace distance.
        if (
            preferences.workplace_distance_mandatory
            and preferences.maximum_workplace_distance_km is not None
            and property_item["workplace_distance_km"]
            > preferences.maximum_workplace_distance_km
        ):
            continue

        # Never compromise on mandatory hospital distance.
        if (
            preferences.hospital_distance_mandatory
            and preferences.maximum_hospital_distance_km is not None
            and property_item["hospital_distance_km"]
            > preferences.maximum_hospital_distance_km
        ):
            continue

        # Budget can be relaxed for closest alternatives.
        alternative_candidates.append(
            property_item
        )

    closest_alternatives = sorted(
        alternative_candidates,
        key=lambda property_item: (
            property_item["failed_mandatory_count"],
            -property_item["suitability_score"],
            abs(
                property_item["monthly_rent"]
                - preferences.monthly_budget
            ),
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
        "rejected_properties": rejected_properties,
    }