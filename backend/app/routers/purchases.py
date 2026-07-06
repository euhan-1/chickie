from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import Connection

from app.db import get_conn
from app.deps import Profile, get_current_profile
from app.queries import purchases as q

router = APIRouter(prefix="/api/v1/purchase-records", tags=["purchases"])


class PurchaseRecordIn(BaseModel):
    item_id: str
    supplier_id: str | None = None
    date: str
    expected_delivery: str
    quantity: float
    unit_price: float


@router.post("")
def submit_order(
    records: list[PurchaseRecordIn],
    profile: Profile = Depends(get_current_profile),
    conn: Connection = Depends(get_conn),
):
    return q.submit_order(conn, profile.organization_id, [r.model_dump() for r in records])


@router.patch("/{record_id}/deliver")
def mark_delivered(
    record_id: str,
    profile: Profile = Depends(get_current_profile),
    conn: Connection = Depends(get_conn),
):
    updated = q.mark_delivered(conn, record_id, profile.organization_id)
    if updated is None:
        raise HTTPException(status_code=404, detail="purchase_record not found")
    return updated
