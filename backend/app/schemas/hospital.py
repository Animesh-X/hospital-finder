import uuid
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.common import PaginatedResult
from app.schemas.vaccine import HospitalVaccineResponse


class HospitalCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    address: str = Field(min_length=5, max_length=255)
    city: str = Field(min_length=2, max_length=100)
    pincode: str = Field(min_length=3, max_length=20)
    phone: str = Field(min_length=7, max_length=30)


class HospitalUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=160)
    address: str | None = Field(default=None, min_length=5, max_length=255)
    city: str | None = Field(default=None, min_length=2, max_length=100)
    pincode: str | None = Field(default=None, min_length=3, max_length=20)
    phone: str | None = Field(default=None, min_length=7, max_length=30)


class HospitalResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    address: str
    city: str
    pincode: str
    phone: str
    admin_id: uuid.UUID


class HospitalSearchItem(BaseModel):
    id: uuid.UUID
    name: str
    address: str
    city: str
    pincode: str
    phone: str
    lowest_price: Decimal | None
    vaccines: list[HospitalVaccineResponse]


class HospitalSearchResponse(PaginatedResult[HospitalSearchItem]):
    pass


class HospitalDetailResponse(HospitalResponse):
    vaccines: list[HospitalVaccineResponse]


class AvailabilitySlotItem(BaseModel):
    slot_capacity_id: uuid.UUID
    hospital_vaccine_id: uuid.UUID
    vaccine_id: uuid.UUID
    vaccine_name: str
    date: date
    total_slots: int
    booked_slots: int
    available_slots: int
    price_per_dose: Decimal


class AvailabilityDayItem(BaseModel):
    date: date
    slots: list[AvailabilitySlotItem]


class AvailabilityResponse(BaseModel):
    hospital: HospitalResponse
    availability: list[AvailabilityDayItem]
