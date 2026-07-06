from dataclasses import dataclass

import httpx
from fastapi import Depends, Header, HTTPException
from sqlalchemy import Connection, text

from app.config import settings
from app.db import get_conn


@dataclass
class SupabaseUser:
    id: str
    email: str | None


@dataclass
class Profile:
    id: str
    organization_id: str
    role: str


def get_current_user(authorization: str = Header(...)) -> SupabaseUser:
    if not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")
    token = authorization.split(" ", 1)[1]

    response = httpx.get(
        f"{settings.supabase_url}/auth/v1/user",
        headers={"Authorization": f"Bearer {token}", "apikey": settings.supabase_anon_key},
        timeout=10,
    )
    if response.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    data = response.json()
    return SupabaseUser(id=data["id"], email=data.get("email"))


def get_current_profile(
    user: SupabaseUser = Depends(get_current_user),
    conn: Connection = Depends(get_conn),
) -> Profile:
    row = conn.execute(
        text("SELECT id, organization_id, role FROM profiles WHERE id = :uid"),
        {"uid": user.id},
    ).mappings().first()

    if row is None:
        raise HTTPException(status_code=404, detail="PROFILE_NOT_FOUND")

    return Profile(id=str(row["id"]), organization_id=str(row["organization_id"]), role=row["role"])
