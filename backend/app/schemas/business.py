import uuid
from pydantic import BaseModel, ConfigDict


class BusinessOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    address: str | None
    phone: str | None
    opening_hours: str | None