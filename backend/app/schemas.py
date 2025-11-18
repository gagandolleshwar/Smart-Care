from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

class UserBase(BaseModel):
    email: str
    full_name: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int

    class Config:
        orm_mode = True

class AppointmentBase(BaseModel):
    appointment_time: datetime

class AppointmentCreate(AppointmentBase):
    availability_id: int

class Appointment(AppointmentBase):
    id: int
    patient_id: int
    availability_id: int

    class Config:
        orm_mode = True

class AvailabilityBase(BaseModel):
    start_time: datetime
    end_time: datetime

class AvailabilityCreate(AvailabilityBase):
    pass

class Availability(AvailabilityBase):
    id: int
    doctor_id: int
    is_booked: bool

    class Config:
        orm_mode = True
