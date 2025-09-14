# app/services/users.py
from typing import Optional, Dict
from ..crypto import hash_password, verify_password   # ⬅️ from crypto, not security

# demo in-memory users: username -> {"password": <hash>, "role": "user"|"admin"}
_users: Dict[str, Dict[str, str]] = {}

def create_user(username: str, password: str, role: str) -> Dict[str, str]:
    if username in _users:
        raise ValueError("Username already exists")
    _users[username] = {"password": hash_password(password), "role": role}
    return {"username": username, "role": role}

def get_user_record(username: str) -> Optional[Dict[str, str]]:
    return _users.get(username)

def check_credentials(username: str, password: str) -> Optional[Dict[str, str]]:
    rec = _users.get(username)
    if not rec:
        return None
    if not verify_password(password, rec["password"]):
        return None
    return rec
