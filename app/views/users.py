from fastapi import APIRouter, Depends
from ..schemas.models import UserPublic
from ..security import get_current_user, require_role

router = APIRouter(prefix="", tags=["users"])

@router.get("/me", response_model=UserPublic, summary="Current user profile")
def read_me(user = Depends(get_current_user)):
    return UserPublic(username=user["username"], role=user["role"])

@router.get("/admin/ping", summary="Admin-only demo endpoint")
def admin_ping(user = Depends(require_role("admin"))):
    return {"ok": True, "message": "pong (admin)"}
