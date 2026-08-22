from backend.models import UserRegistration
from backend.security import create_access_token,hash_password,decode_access_token, verify_password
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

from backend.models import (
    Property,
    RecommendationResponse,
    UserLogin,
    TenantPreferences,
)
from backend.property_repository import get_all_properties
from backend.recommendation_service import recommend_properties


router = APIRouter(prefix="/api/v1")
security = HTTPBearer()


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
    existing_user = get_user_by_email(user.email)

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="User with this email already exists"
        )

    password_hash = hash_password(user.password)

    user_id = create_user(
        email=user.email,
        password_hash=password_hash
    )

    return {
        "message": "User registered successfully",
        "user_id": user_id,
        "email": user.email
    }

@router.post("/users/login")
def login_user(user: UserLogin):
    existing_user = get_user_by_email(user.email)

    if existing_user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    password_is_valid = verify_password(
        user.password,
        existing_user["password_hash"]
    )
    access_token = create_access_token(
        existing_user["user_id"],
        existing_user["email"],
    )

    if not password_is_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": existing_user["user_id"],
        "email": existing_user["email"],
    }
