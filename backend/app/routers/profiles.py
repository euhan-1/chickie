from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import Connection

from app.db import get_conn
from app.deps import Profile, SupabaseUser, get_current_profile, get_current_user
from app.queries import profiles as q

router = APIRouter(prefix="/api/v1/profiles", tags=["profiles"])


class ProfilePatch(BaseModel):
    name: str | None = None
    phone: str | None = None
    bio: str | None = None
    avatar_url: str | None = None
    theme: str | None = None
    accent_color: str | None = None


@router.get("/me")
def get_my_profile(
    user: SupabaseUser = Depends(get_current_user),
    conn: Connection = Depends(get_conn),
):
    profile = q.get_profile(conn, user.id)
    if profile is None:
        raise HTTPException(status_code=404, detail="PROFILE_NOT_FOUND")
    return profile


@router.patch("/me")
def patch_my_profile(
    patch: ProfilePatch,
    profile: Profile = Depends(get_current_profile),
    conn: Connection = Depends(get_conn),
):
    updates = patch.model_dump(exclude_none=True)
    updated = q.update_profile(conn, profile.id, profile.organization_id, updates)
    if updated is None:
        raise HTTPException(status_code=404, detail="PROFILE_NOT_FOUND")
    return updated
