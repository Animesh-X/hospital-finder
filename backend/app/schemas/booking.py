import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.models.booking import BookingStatus


class BookingCreate(BaseModel):
    slot_capacity_id: uuid.UUID
    hospital_vaccine_id: uuid.UUID


class BookingModify(BaseModel):
    slot_capacity_id: uuid.UUID
    hospital_vaccine_id: uuid.UUID


class BookingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    user_id: uuid.UUID
    patient_name: str
    slot_capacity_id: uuid.UUID
    hospital_vaccine_id: uuid.UUID
    hospital_id: uuid.UUID
    hospital_name: str
    vaccine_id: uuid.UUID
    vaccine_name: str
    booking_date: date
    locked_price: Decimal
    status: BookingStatus
    booked_at: datetime
    confirmation_code: str


class BookingListResponse(BaseModel):
    items: list[BookingResponse]
