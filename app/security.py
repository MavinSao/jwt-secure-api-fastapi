# app/security.py
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, Callable
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from .config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_SECONDS
from .services.users import get_user_record   # now safe: users.py no longer imports security.py

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

def create_access_token(sub: str, role: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": sub,
        "role": role,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(seconds=ACCESS_TOKEN_EXPIRE_SECONDS)).timestamp()),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(token: str = Depends(oauth2_scheme)) -> Dict[str, Any]:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(401, "Token expired")
    except jwt.PyJWTError:
        raise HTTPException(401, "Invalid token")

    username = payload.get("sub")
    role = payload.get("role")
    if not username or not get_user_record(username):
        raise HTTPException(401, "Invalid user")
    return {"username": username, "role": role}

def require_role(*allowed: str) -> Callable:
    def _guard(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
        if user["role"] not in allowed:
            raise HTTPException(403, "Forbidden: insufficient role")
        return user
    return _guard
