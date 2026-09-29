from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field
from app.models.user import UserRole

class UserBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=150)
    email: EmailStr
    role: UserRole
    council_number: Optional[str] = Field(None, max_length=20, description="CRM, COREN, etc.")
    council_uf: Optional[str] = Field(None, min_length=2, max_length=2)
    specialty: Optional[str] = Field(None, max_length=100)

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, description="Senha de no mínimo 8 dígitos")

class UserUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=150)
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None
    council_number: Optional[str] = None
    council_uf: Optional[str] = None
    specialty: Optional[str] = None
    is_active: Optional[bool] = None

class UserResponse(UserBase):
    id: UUID
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

