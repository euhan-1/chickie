from fastapi import APIRouter, Depends
from sqlalchemy import Connection

from app.db import get_conn
from app.deps import Profile, get_current_profile
from app.queries import store as q

router = APIRouter(prefix="/api/v1/store", tags=["store"])


@router.get("")
def get_store(
    profile: Profile = Depends(get_current_profile),
    conn: Connection = Depends(get_conn),
):
    return q.get_store_bundle(conn, profile.organization_id)
