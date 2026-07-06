from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Connection

from app.db import get_conn
from app.deps import Profile, get_current_profile
from app.queries import promotions as q

router = APIRouter(prefix="/api/v1/promotions", tags=["promotions"])


@router.patch("/{promotion_id}/activate")
def activate_promotion(
    promotion_id: str,
    profile: Profile = Depends(get_current_profile),
    conn: Connection = Depends(get_conn),
):
    updated = q.activate_promotion(conn, promotion_id, profile.organization_id)
    if updated is None:
        raise HTTPException(status_code=404, detail="promotion not found")
    return updated
