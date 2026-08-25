from backend.models import UserRegistration
from backend.security import (
    create_access_token,
    hash_password,
    decode_access_token,
    verify_password,
)
from backend.user_repository import create_user, get_user_by_email

from backend.tenant_repository import (
    delete_tenant_search,
    get_tenant_search_history,
    save_tenant_search,
)

from backend.favorite_repository import (
    delete_favorite,
    get_favorites,
    save_favorite,
)

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from backend.models import (
    Property,
    RecommendationResponse,
    UserLogin,
    TenantPreferences,
)

from backend.property_repository import get_all_properties
from backend.recommendation_service import recommend_properties
from backend.llm_service import parse_tenant_preferences
from backend.llm_service import answer_property_question
from backend.models import AIAssistantRequest, AIAssistantResponse

router = APIRouter(prefix="/api/v1")
security = HTTPBearer()


class NaturalLanguageRequest(BaseModel):
    text: str


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    try:
        payload = decode_access_token(
            credentials.credentials
        )

        return {
            "user_id": int(payload["sub"]),
            "email": payload["email"],
        }

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
        )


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
def get_search_history(
    _current_user: dict = Depends(get_current_user),
):
    return {
        "search_history": get_tenant_search_history(
            _current_user["user_id"]
        )
    }


@router.delete("/tenant/search-history/{search_id}")
def delete_search_history_item(
    search_id: str,
    _current_user: dict = Depends(get_current_user),
):
    deleted = delete_tenant_search(
        _current_user["user_id"],
        search_id
    )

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

        return properties.to_dict(
            orient="records"
        )

    except ValueError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        ) from error


@router.post(
    "/tenant/recommendations",
    response_model=RecommendationResponse
)
def get_property_recommendations(
    preferences: TenantPreferences,
    _current_user: dict = Depends(get_current_user),
):
    try:
        save_tenant_search(
            _current_user["user_id"],
            preferences.model_dump()
        )

        return recommend_properties(preferences)

    except ValueError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error)
        ) from error


# AI recommendation using natural language
@router.post("/tenant/ai-recommendations")
def get_ai_property_recommendations(
    request: NaturalLanguageRequest,
    _current_user: dict = Depends(get_current_user),
):
    try:
        # Convert user's normal sentence into structured data
        parsed_data = parse_tenant_preferences(
            request.text
        )

        # Mistral may return null when the user does not mention
        # some boolean requirements.
        boolean_fields = [
            "furnished_required",
            "parking_required",
            "lift_required",
            "wheelchair_access_required",
            "budget_mandatory",
            "bedrooms_mandatory",
            "parking_mandatory",
            "lift_mandatory",
            "furnished_mandatory",
            "workplace_distance_mandatory",
            "hospital_distance_mandatory",
        ]

        for field in boolean_fields:
            if parsed_data.get(field) is None:
                parsed_data[field] = False

        # Convert dictionary into TenantPreferences model
        preferences = TenantPreferences(
            **parsed_data
        )

        # Save AI search in search history
        save_tenant_search(
            _current_user["user_id"],
            preferences.model_dump()
        )

        # Send preferences to recommendation system
        return recommend_properties(
            preferences
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


@router.get("/tenant/favorites")
def get_tenant_favorites(
    _current_user: dict = Depends(get_current_user),
):
    return {
        "favorites": get_favorites(
            _current_user["user_id"]
        )
    }


@router.delete("/tenant/favorites/{property_id}")
def remove_tenant_favorite(
    property_id: int,
    _current_user: dict = Depends(get_current_user),
):
    deleted = delete_favorite(
        _current_user["user_id"],
        property_id
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Property is not in favorites"
        )

    return {
        "message": "Property removed from favorites successfully",
        "property_id": property_id
    }


@router.post("/tenant/favorites/{property_id}")
def add_tenant_favorite(
    property_id: int,
    _current_user: dict = Depends(get_current_user),
):
    saved = save_favorite(
        _current_user["user_id"],
        property_id
    )

    if not saved:
        raise HTTPException(
            status_code=409,
            detail="Property is already in favorites"
        )

    return {
        "message": "Property added to favorites successfully",
        "property_id": property_id
    }


@router.post("/users/register")
def register_user(user: UserRegistration):
    existing_user = get_user_by_email(
        user.email
    )

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="User with this email already exists"
        )

    password_hash = hash_password(
        user.password
    )

    user_id = create_user(
        email=user.email,
        password_hash=password_hash
    )

    return {
        "message": "User registered successfully",
        "user_id": user_id,
        "email": user.email
    }
@router.post(
    "/tenant/ai-assistant",
    response_model=AIAssistantResponse,
)
def ai_property_assistant(
    request: AIAssistantRequest,
):
    try:
        result = answer_property_question(
            request.message
        )

        return {
            "answer": result["answer"],
            "parsed_preferences": result[
                "parsed_preferences"
            ],
            "retrieved_properties": result[
                "retrieved_properties"
            ],
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"AI assistant error: {str(error)}",
        )

@router.post("/users/login")
def login_user(user: UserLogin):
    existing_user = get_user_by_email(
        user.email
    )

    if existing_user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    password_is_valid = verify_password(
        user.password,
        existing_user["password_hash"]
    )

    if not password_is_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    access_token = create_access_token(
        existing_user["user_id"],
        existing_user["email"],
    )

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": existing_user["user_id"],
        "email": existing_user["email"],
    }
