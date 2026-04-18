import uuid
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.database import get_db
from app.middleware.auth import get_current_admin
from app.models.booking import Booking, BookingStatus
from app.models.hospital import Hospital
from app.models.user import User
from app.models.vaccine import HospitalVaccine, SlotCapacity, Vaccine
from app.schemas.booking import BookingListResponse, BookingResponse
from app.schemas.common import APIResponse
from app.schemas.hospital import HospitalCreate, HospitalDetailResponse, HospitalResponse, HospitalUpdate
from app.schemas.vaccine import (
    HospitalVaccineCreate,
    HospitalVaccineResponse,
    HospitalVaccineUpdate,
    SlotCapacityCreate,
    SlotCapacityResponse,
    VaccineCreate,
    VaccineResponse,
)
from app.utils.responses import success_response


router = APIRouter(prefix="/admin", tags=["admin"])


def serialize_booking(booking: Booking) -> BookingResponse:
    slot = booking.slot_capacity
    hospital_vaccine = slot.hospital_vaccine
    return BookingResponse(
        id=booking.id,
        user_id=booking.user_id,
        patient_name=booking.user.name,
        slot_capacity_id=slot.id,
        hospital_vaccine_id=hospital_vaccine.id,
        hospital_id=hospital_vaccine.hospital.id,
        hospital_name=hospital_vaccine.hospital.name,
        vaccine_id=hospital_vaccine.vaccine.id,
        vaccine_name=hospital_vaccine.vaccine.name,
        booking_date=slot.date,
        locked_price=booking.locked_price,
        status=booking.status,
        booked_at=booking.booked_at,
        confirmation_code=booking.confirmation_code,
    )


@router.post("/hospitals", response_model=APIResponse[HospitalResponse], status_code=status.HTTP_201_CREATED)
async def create_hospital(
    payload: HospitalCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    hospital = Hospital(admin_id=current_admin.id, **payload.model_dump())
    db.add(hospital)
    await db.commit()
    await db.refresh(hospital)
    return success_response("Hospital created successfully", HospitalResponse.model_validate(hospital))


@router.get("/hospitals", response_model=APIResponse[list[HospitalDetailResponse]])
async def list_my_hospitals(
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Hospital)
        .options(selectinload(Hospital.hospital_vaccines).selectinload(HospitalVaccine.vaccine))
        .where(Hospital.admin_id == current_admin.id)
        .order_by(Hospital.name.asc())
    )
    hospitals = result.scalars().unique().all()
    data = [
        HospitalDetailResponse(
            **HospitalResponse.model_validate(hospital).model_dump(),
            vaccines=[
                HospitalVaccineResponse(
                    id=hv.id,
                    hospital_id=hospital.id,
                    vaccine=VaccineResponse.model_validate(hv.vaccine),
                    price_per_dose=hv.price_per_dose,
                )
                for hv in hospital.hospital_vaccines
            ],
        )
        for hospital in hospitals
    ]
    return success_response("Admin hospitals fetched successfully", data)


@router.put("/hospitals/{hospital_id}", response_model=APIResponse[HospitalResponse])
async def update_hospital(
    hospital_id: uuid.UUID,
    payload: HospitalUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Hospital).where(Hospital.id == hospital_id, Hospital.admin_id == current_admin.id)
    )
    hospital = result.scalar_one_or_none()
    if hospital is None:
        raise HTTPException(status_code=404, detail="Hospital not found")

    for key, value in payload.model_dump(exclude_none=True).items():
        setattr(hospital, key, value)

    await db.commit()
    await db.refresh(hospital)
    return success_response("Hospital updated successfully", HospitalResponse.model_validate(hospital))


@router.post("/vaccines", response_model=APIResponse[VaccineResponse], status_code=status.HTTP_201_CREATED)
async def create_vaccine(
    payload: VaccineCreate,
    _: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.execute(select(Vaccine).where(func.lower(Vaccine.name) == payload.name.lower()))
    vaccine = existing.scalar_one_or_none()
    if vaccine:
        return success_response("Vaccine already exists", VaccineResponse.model_validate(vaccine))

    vaccine = Vaccine(**payload.model_dump())
    db.add(vaccine)
    await db.commit()
    await db.refresh(vaccine)
    return success_response("Vaccine created successfully", VaccineResponse.model_validate(vaccine))


@router.get("/vaccines", response_model=APIResponse[list[VaccineResponse]])
async def list_vaccines(
    _: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Vaccine).order_by(Vaccine.name.asc()))
    vaccines = [VaccineResponse.model_validate(item) for item in result.scalars().all()]
    return success_response("Vaccines fetched successfully", vaccines)


@router.post("/hospitals/{hospital_id}/vaccines", response_model=APIResponse[HospitalVaccineResponse], status_code=201)
async def add_hospital_vaccine(
    hospital_id: uuid.UUID,
    payload: HospitalVaccineCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    hospital_result = await db.execute(
        select(Hospital)
        .options(selectinload(Hospital.hospital_vaccines))
        .where(Hospital.id == hospital_id, Hospital.admin_id == current_admin.id)
    )
    hospital = hospital_result.scalar_one_or_none()
    if hospital is None:
        raise HTTPException(status_code=404, detail="Hospital not found")

    vaccine_result = await db.execute(select(Vaccine).where(Vaccine.id == payload.vaccine_id))
    vaccine = vaccine_result.scalar_one_or_none()
    if vaccine is None:
        raise HTTPException(status_code=404, detail="Vaccine not found")

    duplicate = next((item for item in hospital.hospital_vaccines if item.vaccine_id == payload.vaccine_id), None)
    if duplicate:
        raise HTTPException(status_code=409, detail="Vaccine already mapped to this hospital")

    hospital_vaccine = HospitalVaccine(
        hospital_id=hospital.id,
        vaccine_id=payload.vaccine_id,
        price_per_dose=payload.price_per_dose,
    )
    db.add(hospital_vaccine)
    await db.commit()
    await db.refresh(hospital_vaccine)
    await db.refresh(vaccine)
    return success_response(
        "Hospital vaccine created successfully",
        HospitalVaccineResponse(
            id=hospital_vaccine.id,
            hospital_id=hospital.id,
            vaccine=VaccineResponse.model_validate(vaccine),
            price_per_dose=hospital_vaccine.price_per_dose,
        ),
    )


@router.put("/hospital-vaccines/{hospital_vaccine_id}", response_model=APIResponse[HospitalVaccineResponse])
async def update_hospital_vaccine(
    hospital_vaccine_id: uuid.UUID,
    payload: HospitalVaccineUpdate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(HospitalVaccine)
        .options(joinedload(HospitalVaccine.hospital), joinedload(HospitalVaccine.vaccine))
        .where(HospitalVaccine.id == hospital_vaccine_id)
    )
    hospital_vaccine = result.scalar_one_or_none()
    if hospital_vaccine is None or hospital_vaccine.hospital.admin_id != current_admin.id:
        raise HTTPException(status_code=404, detail="Hospital vaccine not found")

    hospital_vaccine.price_per_dose = payload.price_per_dose
    await db.commit()
    await db.refresh(hospital_vaccine)
    return success_response(
        "Hospital vaccine updated successfully",
        HospitalVaccineResponse(
            id=hospital_vaccine.id,
            hospital_id=hospital_vaccine.hospital_id,
            vaccine=VaccineResponse.model_validate(hospital_vaccine.vaccine),
            price_per_dose=hospital_vaccine.price_per_dose,
        ),
    )


@router.post("/hospital-vaccines/{hospital_vaccine_id}/slots", response_model=APIResponse[list[SlotCapacityResponse]])
async def create_slot_capacities(
    hospital_vaccine_id: uuid.UUID,
    payload: SlotCapacityCreate,
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    if payload.end_date < payload.start_date:
        raise HTTPException(status_code=422, detail="end_date must be on or after start_date")

    hospital_vaccine_result = await db.execute(
        select(HospitalVaccine)
        .options(joinedload(HospitalVaccine.hospital))
        .where(HospitalVaccine.id == hospital_vaccine_id)
    )
    hospital_vaccine = hospital_vaccine_result.scalar_one_or_none()
    if hospital_vaccine is None or hospital_vaccine.hospital.admin_id != current_admin.id:
        raise HTTPException(status_code=404, detail="Hospital vaccine not found")

    created_or_updated: list[SlotCapacityResponse] = []
    cursor = payload.start_date
    while cursor <= payload.end_date:
        slot_result = await db.execute(
            select(SlotCapacity).where(
                SlotCapacity.hospital_vaccine_id == hospital_vaccine_id, SlotCapacity.date == cursor
            )
        )
        slot = slot_result.scalar_one_or_none()
        if slot is None:
            slot = SlotCapacity(
                hospital_vaccine_id=hospital_vaccine_id,
                date=cursor,
                total_slots=payload.total_slots,
                booked_slots=0,
            )
            db.add(slot)
        else:
            if slot.booked_slots > payload.total_slots:
                raise HTTPException(
                    status_code=409, detail=f"Cannot reduce slots below booked count for {cursor.isoformat()}"
                )
            slot.total_slots = payload.total_slots

        cursor += timedelta(days=1)

    await db.commit()

    refreshed = await db.execute(
        select(SlotCapacity)
        .where(
            SlotCapacity.hospital_vaccine_id == hospital_vaccine_id,
            SlotCapacity.date >= payload.start_date,
            SlotCapacity.date <= payload.end_date,
        )
        .order_by(SlotCapacity.date.asc())
    )
    for slot in refreshed.scalars().all():
        created_or_updated.append(SlotCapacityResponse.model_validate(slot))

    return success_response("Slot capacities saved successfully", created_or_updated)


@router.get("/hospitals/{hospital_id}/bookings", response_model=APIResponse[BookingListResponse])
async def hospital_bookings(
    hospital_id: uuid.UUID,
    date_value: date = Query(alias="date"),
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    hospital_result = await db.execute(
        select(Hospital).where(Hospital.id == hospital_id, Hospital.admin_id == current_admin.id)
    )
    hospital = hospital_result.scalar_one_or_none()
    if hospital is None:
        raise HTTPException(status_code=404, detail="Hospital not found")

    bookings_result = await db.execute(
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
        .join(Booking.slot_capacity)
        .join(SlotCapacity.hospital_vaccine)
        .where(HospitalVaccine.hospital_id == hospital_id, SlotCapacity.date == date_value)
        .order_by(Booking.booked_at.desc())
    )
    items = [serialize_booking(item) for item in bookings_result.scalars().unique().all()]
    return success_response("Hospital bookings fetched successfully", BookingListResponse(items=items))


@router.get("/dashboard/summary", response_model=APIResponse[dict])
async def dashboard_summary(
    current_admin: User = Depends(get_current_admin),
    db: AsyncSession = Depends(get_db),
):
    today = date.today()
    summary_result = await db.execute(
        select(
            func.count(Booking.id).label("today_bookings"),
            func.count(func.distinct(Hospital.id)).label("hospital_count"),
        )
        .select_from(Booking)
        .join(Booking.slot_capacity)
        .join(SlotCapacity.hospital_vaccine)
        .join(HospitalVaccine.hospital)
        .where(Hospital.admin_id == current_admin.id, SlotCapacity.date == today)
    )
    today_bookings, hospital_count = summary_result.one()

    return success_response(
        "Dashboard summary fetched successfully",
        {
            "date": today,
            "today_bookings": today_bookings,
            "hospital_count": hospital_count,
        },
    )
