from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel, Field
from starlette import status
from pwdlib import PasswordHash

from database import db_dependency
from models import User


class CreateUserRequest(BaseModel):
    first_name: str = Field(min_length=3, max_length=20)
    last_name: str = Field(min_length=3, max_length=20)
    email: str = Field(min_length=3, max_length=50)
    username: str = Field(min_length=1)
    password: str = Field(min_length=6)
    role: str = Field(min_length=3)
    created_at: datetime
    updated_at: datetime
    created_by: str
    updated_by: str


router = APIRouter()

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def compare_hashed_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(db: db_dependency, user_request: CreateUserRequest):
    hashed_password = hash_password(user_request.password)
    new_user = User(**user_request.model_dump())
    new_user.is_active = True
    new_user.password = hashed_password
    db.add(new_user)
    db.commit()
