from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import Connection

from app.db import get_conn
from app.deps import SupabaseUser, get_current_user
from app.queries import accounts as q

router = APIRouter(prefix="/api/v1/accounts", tags=["accounts"])


class AccountIn(BaseModel):
    org_name: str
    user_name: str
    role: str
    seed_demo: bool = False


@router.post("")
def create_account(
    body: AccountIn,
    user: SupabaseUser = Depends(get_current_user),
    conn: Connection = Depends(get_conn),
):
    return q.create_account(
        conn,
        user_id=user.id,
        email=user.email,
        org_name=body.org_name,
        user_name=body.user_name,
        role=body.role,
        seed_demo=body.seed_demo,
    )
