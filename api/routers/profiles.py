from typing import Any
from fastapi import APIRouter, Depends, HTTPException

from api.db import get_db
from database.repositories.profile_repository import ProfileRepository
from api.security import get_current_user

router = APIRouter(prefix="/api/v1/profile", tags=["profile"])

@router.get("/")
def get_profile(
    db = Depends(get_db),
    user_id: int = Depends(get_current_user)
) -> Any:
    """Get the current user's complete profile."""
    repo = ProfileRepository(db)
    profile = repo.get_by_user_id(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile

@router.put("/")
def update_profile(
    data: dict,
    db = Depends(get_db),
    user_id: int = Depends(get_current_user)
) -> Any:
    """Upsert the user's profile."""
    repo = ProfileRepository(db)
    
    # Mapping frontend keys to database keys
    profile_data = {
        "full_name": data.get("name"),
        "role": data.get("role"),
        "bio": data.get("bio"),
        "base_location": data.get("location"),
        "email_contact": data.get("email"),
        "timeline": data.get("timeline"),
        "education": data.get("education"),
    }
    # Remove Nones to only update provided
    profile_data = {k: v for k, v in profile_data.items() if v is not None}
    
    return repo.upsert_profile(user_id, **profile_data)
