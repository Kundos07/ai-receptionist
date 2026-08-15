import uuid
from datetime import date, time, datetime
from pydantic import BaseModel, ConfigDict


class OverviewOut(BaseModel):
    total_customers: int
    total_appointments: int
    upcoming_appointments: int
    conversations_needing_attention: int


class AppointmentSummaryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    customer_name: str
    service_name: str
    appointment_date: date
    appointment_time: time
    status: str


class ConversationSummaryOut(BaseModel):
    id: uuid.UUID
    customer_name: str | None
    last_message: str | None
    status: str
    updated_at: datetime


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    sender: str
    content: str
    created_at: datetime


class ConversationDetailOut(BaseModel):
    id: uuid.UUID
    customer_name: str | None
    status: str
    messages: list[MessageOut]