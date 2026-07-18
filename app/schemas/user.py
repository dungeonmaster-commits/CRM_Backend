# app/schemas/user.py

import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr,ConfigDict

class UserCreate(BaseModel):
    name:str
    email:EmailStr
    password:str
    role:str="rep"


class UserLogin(BaseModel):
    email:EmailStr
    password:str


class UserResponse(BaseModel):
    id:uuid.UUID
    name:str
    email:EmailStr
    role:str
    created_at:datetime

    model_config=ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token:str
    token_type:str="bearer"