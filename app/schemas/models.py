from typing import Optional, Literal
from pydantic import BaseModel

Role = Literal["user", "admin"]

class UserCreate(BaseModel):
    username: str
    password: str
    role: Role = "user"
    class Config:
        json_schema_extra = {"example": {"username": "alice", "password": "secret", "role": "user"}}

class UserPublic(BaseModel):
    username: str
    role: Role

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class Item(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    owner: Optional[str] = None
    class Config:
        json_schema_extra = {"example": {"id": 1, "name": "notebook", "description": "grid A5"}}
