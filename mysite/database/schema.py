from pydantic import BaseModel, EmailStr
from typing import Optional
from .models import RoleChoices, SpecializationChoices
from datetime import datetime


class Login(BaseModel):
    username: str
    password: str


class UserProfileInputSchema(BaseModel):
    first_name: str
    last_name: str
    username: str
    email: EmailStr
    password: str
    phone_number: Optional[str] = None


class UserProfileOutSchema(BaseModel):
    id: int
    first_name: str
    last_name: str
    username: str
    email: EmailStr
    phone_number: Optional[str]
    user_role: RoleChoices
    register_date: datetime

    class Config:
        from_attributes = True


class DoctorProfileInputSchema(BaseModel):
    specialization: SpecializationChoices
    bio: Optional[str] = None
    experience_years: Optional[int] = None


class DoctorProfileOutSchema(BaseModel):
    id: int
    user_id: int
    specialization: SpecializationChoices
    bio: Optional[str]
    experience_years: Optional[int]

    class Config:
        from_attributes = True


class SlotInputSchema(BaseModel):
    slot_datetime: datetime


class SlotOutSchema(BaseModel):
    id: int
    doctor_id: int
    slot_datetime: datetime
    is_booked: bool

    class Config:
        from_attributes = True


class AppointmentInputSchema(BaseModel):
    slot_id: int


class AppointmentOutSchema(BaseModel):
    id: int
    patient_id: int
    slot_id: int
    created_date: datetime

    class Config:
        from_attributes = True