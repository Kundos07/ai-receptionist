import uuid
from datetime import date, time, datetime
from pydantic import BaseModel, ConfigDict


class AppointmentCreate(BaseModel):
    customer_id: uuid.UUID
    service_id: uuid.UUID
    appointment_date: date
    appointment_time: time


class AppointmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    customer_id: uuid.UUID
    service_id: uuid.UUID
    appointment_date: date
    appointment_time: time
    status: str
    created_at: datetime


class AvailabilityResponse(BaseModel):
    available: bool