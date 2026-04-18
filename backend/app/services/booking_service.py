import uuid
from datetime import datetime, timezone
from decimal import Decimal

from fastapi import HTTPException, status
from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.booking import Booking, BookingStatus
from app.models.hospital import Hospital
from app.models.user import User
from app.models.vaccine import HospitalVaccine, SlotCapacity, Vaccine
from app.schemas.booking import BookingCreate, BookingModify, BookingResponse


def _generate_confirmation_code() -> str:
    return uuid.uuid4().hex[:8].upper()


def _serialize_booking(booking: Booking) -> BookingResponse:
    slot = booking.slot_capacity
    hospital_vaccine = slot.hospital_vaccine
    hospital = hospital_vaccine.hospital
    vaccine = hospital_vaccine.vaccine
    return BookingResponse(
        id=booking.id,
        user_id=booking.user_id,
        patient_name=booking.user.name,
        slot_capacity_id=booking.slot_capacity_id,
        hospital_vaccine_id=hospital_vaccine.id,
        hospital_id=hospital.id,
        hospital_name=hospital.name,
        vaccine_id=vaccine.id,
        vaccine_name=vaccine.name,
        booking_date=slot.date,
        locked_price=booking.locked_price,
        status=booking.status,
        booked_at=booking.booked_at,
        confirmation_code=booking.confirmation_code,
    )


async def create_booking(
    db: AsyncSession, current_user: User, payload: BookingCreate
) -> BookingResponse:
    try:
        slot_query: Select[tuple[SlotCapacity]] = (
            select(SlotCapacity)
            .where(SlotCapacity.id == payload.slot_capacity_id)
            .with_for_update()
        )
        slot = (await db.execute(slot_query)).scalar_one_or_none()
        if slot is None or slot.hospital_vaccine_id != payload.hospital_vaccine_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Slot capacity not found")

        hospital_vaccine = (
            await db.execute(
                select(HospitalVaccine)
                .where(HospitalVaccine.id == payload.hospital_vaccine_id)
                .with_for_update()
            )
        ).scalar_one_or_none()
        if hospital_vaccine is None or hospital_vaccine.id != slot.hospital_vaccine_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Hospital vaccine not found",
            )

        existing_booking = await db.execute(
            select(Booking).where(
                Booking.user_id == current_user.id,
                Booking.slot_capacity_id == payload.slot_capacity_id,
                Booking.status == BookingStatus.CONFIRMED,
            )
        )
        if existing_booking.scalar_one_or_none() is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already booked")

        if slot.booked_slots >= slot.total_slots:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No slots available")

        slot.booked_slots += 1
        booking = Booking(
            user_id=current_user.id,
            slot_capacity_id=slot.id,
            locked_price=Decimal(hospital_vaccine.price_per_dose),
            status=BookingStatus.CONFIRMED,
            booked_at=datetime.now(timezone.utc),
            confirmation_code=_generate_confirmation_code(),
        )
        db.add(booking)
        await db.flush()
        await db.commit()
    except Exception:
        await db.rollback()
        raise

    booking_result = await db.execute(
        select(Booking)
        .options(
            joinedload(Booking.user),
            joinedload(Booking.slot_capacity)
            .joinedload(SlotCapacity.hospital_vaccine)
            .joinedload(HospitalVaccine.hospital),
            joinedload(Booking.slot_capacity)
            .joinedload(SlotCapacity.hospital_vaccine)
            .joinedload(HospitalVaccine.vaccine),
        )
        .where(Booking.id == booking.id)
    )
    return _serialize_booking(booking_result.scalar_one())


async def cancel_booking(
    db: AsyncSession, current_user: User, booking_id: uuid.UUID
) -> BookingResponse:
    try:
        booking_query = (
            select(Booking)
            .where(Booking.id == booking_id, Booking.user_id == current_user.id)
            .with_for_update()
        )
        booking = (await db.execute(booking_query)).scalar_one_or_none()
        if booking is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
        if booking.status != BookingStatus.CONFIRMED:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Booking is not active")

        slot = (
            await db.execute(
                select(SlotCapacity).where(SlotCapacity.id == booking.slot_capacity_id).with_for_update()
            )
        ).scalar_one()
        booking.status = BookingStatus.CANCELLED
        slot.booked_slots = max(slot.booked_slots - 1, 0)
        await db.commit()
    except Exception:
        await db.rollback()
        raise

    booking_result = await db.execute(
        select(Booking)
        .options(
            joinedload(Booking.user),
            joinedload(Booking.slot_capacity)
            .joinedload(SlotCapacity.hospital_vaccine)
            .joinedload(HospitalVaccine.hospital),
            joinedload(Booking.slot_capacity)
            .joinedload(SlotCapacity.hospital_vaccine)
            .joinedload(HospitalVaccine.vaccine),
        )
        .where(Booking.id == booking.id)
    )
    return _serialize_booking(booking_result.scalar_one())


async def modify_booking(
    db: AsyncSession, current_user: User, booking_id: uuid.UUID, payload: BookingModify
) -> BookingResponse:
    try:
        booking_query = (
            select(Booking)
            .where(Booking.id == booking_id, Booking.user_id == current_user.id)
            .with_for_update()
        )
        booking = (await db.execute(booking_query)).scalar_one_or_none()
        if booking is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Booking not found")
        if booking.status != BookingStatus.CONFIRMED:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only confirmed bookings can be modified")

        if booking.slot_capacity_id == payload.slot_capacity_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Choose a different slot")

        old_slot = (
            await db.execute(
                select(SlotCapacity)
                .where(SlotCapacity.id == booking.slot_capacity_id)
                .with_for_update()
            )
        ).scalar_one()

        new_slot = (
            await db.execute(
                select(SlotCapacity)
                .where(SlotCapacity.id == payload.slot_capacity_id)
                .with_for_update()
            )
        ).scalar_one_or_none()
        if new_slot is None or new_slot.hospital_vaccine_id != payload.hospital_vaccine_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target slot not found")

        new_hospital_vaccine = (
            await db.execute(
                select(HospitalVaccine)
                .where(HospitalVaccine.id == payload.hospital_vaccine_id)
                .with_for_update()
            )
        ).scalar_one_or_none()
        if new_hospital_vaccine is None or new_hospital_vaccine.id != new_slot.hospital_vaccine_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target vaccine not found")

        duplicate = await db.execute(
            select(Booking).where(
                Booking.user_id == current_user.id,
                Booking.slot_capacity_id == payload.slot_capacity_id,
                Booking.status == BookingStatus.CONFIRMED,
            )
        )
        if duplicate.scalar_one_or_none():
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already booked")

        if new_slot.booked_slots >= new_slot.total_slots:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No slots available")

        old_slot.booked_slots = max(old_slot.booked_slots - 1, 0)
        new_slot.booked_slots += 1
        booking.slot_capacity_id = new_slot.id
        booking.locked_price = Decimal(new_hospital_vaccine.price_per_dose)
        await db.commit()
    except Exception:
        await db.rollback()
        raise

    await db.refresh(booking, attribute_names=["slot_capacity"])
    refreshed = await db.execute(
        select(Booking)
        .options(
            joinedload(Booking.user),
            joinedload(Booking.slot_capacity)
            .joinedload(SlotCapacity.hospital_vaccine)
            .joinedload(HospitalVaccine.hospital),
            joinedload(Booking.slot_capacity)
            .joinedload(SlotCapacity.hospital_vaccine)
            .joinedload(HospitalVaccine.vaccine),
        )
        .where(Booking.id == booking.id)
    )
    return _serialize_booking(refreshed.scalar_one())


async def get_my_bookings(db: AsyncSession, current_user: User) -> list[BookingResponse]:
    result = await db.execute(
        select(Booking)
        .options(
            joinedload(Booking.user),
            joinedload(Booking.slot_capacity)
            .joinedload(SlotCapacity.hospital_vaccine)
            .joinedload(HospitalVaccine.hospital),
            joinedload(Booking.slot_capacity)
            .joinedload(SlotCapacity.hospital_vaccine)
            .joinedload(HospitalVaccine.vaccine),
        )
        .where(Booking.user_id == current_user.id)
        .order_by(Booking.booked_at.desc())
    )
    return [_serialize_booking(item) for item in result.scalars().unique().all()]
