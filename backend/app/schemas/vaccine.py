import uuid
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class VaccineCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=500)


class VaccineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    name: str
    description: str | None


class HospitalVaccineCreate(BaseModel):
    vaccine_id: uuid.UUID
    price_per_dose: Decimal = Field(gt=0)


class HospitalVaccineUpdate(BaseModel):
    price_per_dose: Decimal = Field(gt=0)


class HospitalVaccineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    hospital_id: uuid.UUID
    vaccine: VaccineResponse
    price_per_dose: Decimal


class SlotCapacityCreate(BaseModel):
    start_date: date
    end_date: date
    total_slots: int = Field(ge=0)


class SlotCapacityResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    hospital_vaccine_id: uuid.UUID
    date: date
    total_slots: int
    booked_slots: int
