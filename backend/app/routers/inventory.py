from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import Connection

from app.db import get_conn
from app.deps import Profile, get_current_profile
from app.queries import inventory as q

router = APIRouter(prefix="/api/v1/inventory-items", tags=["inventory"])


class InventoryItemIn(BaseModel):
    name: str
    category: str
    supplier_id: str | None = None
    unit: str
    quantity: float
    par: float
    reorder_point: float
    unit_cost: float


@router.post("")
def create_item(
    item: InventoryItemIn,
    profile: Profile = Depends(get_current_profile),
    conn: Connection = Depends(get_conn),
):
    return q.create_item(conn, profile.organization_id, item.model_dump())


@router.patch("/{item_id}")
def update_item(
    item_id: str,
    item: InventoryItemIn,
    profile: Profile = Depends(get_current_profile),
    conn: Connection = Depends(get_conn),
):
    updated = q.update_item(conn, item_id, profile.organization_id, item.model_dump())
    if updated is None:
        raise HTTPException(status_code=404, detail="inventory_item not found")
    return updated


@router.delete("/{item_id}")
def delete_item(
    item_id: str,
    profile: Profile = Depends(get_current_profile),
    conn: Connection = Depends(get_conn),
):
    deleted = q.delete_item(conn, item_id, profile.organization_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="inventory_item not found")
    return {"id": item_id}
