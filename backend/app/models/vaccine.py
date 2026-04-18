from __future__ import annotations

import uuid
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, Date, ForeignKey, Index, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.booking import Booking
    from app.models.hospital import Hospital


class Vaccine(Base):
    __tablename__ = "vaccines"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)

    hospital_vaccines: Mapped[list["HospitalVaccine"]] = relationship(back_populates="vaccine")


class HospitalVaccine(Base):
    __tablename__ = "hospital_vaccines"
    __table_args__ = (
        UniqueConstraint("hospital_id", "vaccine_id", name="uq_hospital_vaccine"),
        Index("ix_hospital_vaccines_hospital_id", "hospital_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    hospital_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("hospitals.id", ondelete="CASCADE"), nullable=False
    )
    vaccine_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("vaccines.id", ondelete="CASCADE"), nullable=False
    )
    price_per_dose: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    hospital: Mapped["Hospital"] = relationship(back_populates="hospital_vaccines")
    vaccine: Mapped["Vaccine"] = relationship(back_populates="hospital_vaccines")
    slot_capacities: Mapped[list["SlotCapacity"]] = relationship(
        back_populates="hospital_vaccine", cascade="all, delete-orphan"
    )


class SlotCapacity(Base):
    __tablename__ = "slot_capacities"
    __table_args__ = (
        UniqueConstraint("hospital_vaccine_id", "date", name="uq_hospital_vaccine_date"),
        CheckConstraint("booked_slots <= total_slots", name="ck_booked_not_exceed_total"),
        Index("ix_slot_capacities_date", "date"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    hospital_vaccine_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("hospital_vaccines.id", ondelete="CASCADE"), nullable=False
    )
    date: Mapped[date] = mapped_column(Date, nullable=False)
    total_slots: Mapped[int] = mapped_column(Integer, nullable=False)
    booked_slots: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    hospital_vaccine: Mapped["HospitalVaccine"] = relationship(back_populates="slot_capacities")
    bookings: Mapped[list["Booking"]] = relationship(back_populates="slot_capacity")
