from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from ..schemas.models import UserCreate, UserPublic, Token
from ..services.users import create_user, check_credentials
from ..security import create_access_token

router = APIRouter(prefix="", tags=["auth"])

@router.post("/signup", response_model=UserPublic, summary="Create user with role")
def signup(user: UserCreate):
    try:
        rec = create_user(user.username, user.password, user.role)
        return UserPublic(username=rec["username"], role=rec["role"])
    except ValueError as e:
        raise HTTPException(400, str(e))

@router.post("/login", response_model=Token, summary="Get JWT access token")
def login(form: OAuth2PasswordRequestForm = Depends()):
    rec = check_credentials(form.username, form.password)
    if not rec:
        raise HTTPException(400, "Invalid username or password")
    token = create_access_token(sub=form.username, role=rec["role"])
    return Token(access_token=token)
