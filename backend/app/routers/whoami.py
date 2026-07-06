from fastapi import APIRouter, Depends

from app.deps import SupabaseUser, get_current_user

router = APIRouter(tags=["whoami"])


@router.get("/api/v1/whoami")
def whoami(user: SupabaseUser = Depends(get_current_user)):
    return {"id": user.id, "email": user.email}
