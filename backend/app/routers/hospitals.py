import uuid
from collections import defaultdict
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import and_, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.hospital import Hospital
from app.models.user import User
from app.models.vaccine import HospitalVaccine, SlotCapacity, Vaccine
from app.schemas.common import APIResponse
from app.schemas.hospital import (
    AvailabilityDayItem,
    AvailabilityResponse,
    AvailabilitySlotItem,
    HospitalDetailResponse,
    HospitalResponse,
    HospitalSearchItem,
    HospitalSearchResponse,
)
from app.schemas.vaccine import HospitalVaccineResponse, VaccineResponse
from app.utils.responses import success_response


router = APIRouter(tags=["hospitals"])


@router.get("/hospitals", response_model=APIResponse[HospitalSearchResponse])
async def search_hospitals(
    city: str | None = None,
    pincode: str | None = None,
    name: str | None = None,
    vaccine: str | None = None,
    min_price: float | None = None,
    max_price: float | None = None,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    filters = []
    if city:
        filters.append(Hospital.city.ilike(f"%{city}%"))
    if pincode:
        filters.append(Hospital.pincode.ilike(f"%{pincode}%"))
    if name:
        filters.append(Hospital.name.ilike(f"%{name}%"))

    vaccine_filters = []
    if vaccine:
        vaccine_filters.append(Vaccine.name.ilike(f"%{vaccine}%"))
    if min_price is not None:
        vaccine_filters.append(HospitalVaccine.price_per_dose >= min_price)
    if max_price is not None:
        vaccine_filters.append(HospitalVaccine.price_per_dose <= max_price)

    total_query = (
        select(func.count(func.distinct(Hospital.id)))
        .select_from(Hospital)
        .join(Hospital.hospital_vaccines)
        .join(HospitalVaccine.vaccine)
    )
    base_query = (
        select(Hospital)
        .join(Hospital.hospital_vaccines)
        .join(HospitalVaccine.vaccine)
        .options(
            selectinload(Hospital.hospital_vaccines).selectinload(HospitalVaccine.vaccine),
        )
        .distinct()
    )

    if filters:
        total_query = total_query.where(and_(*filters))
        base_query = base_query.where(and_(*filters))
    if vaccine_filters:
        total_query = total_query.where(and_(*vaccine_filters))
        base_query = base_query.where(and_(*vaccine_filters))

    total = (await db.execute(total_query)).scalar_one()
    result = await db.execute(base_query.order_by(Hospital.name).offset(offset).limit(limit))
    hospitals = result.scalars().unique().all()

    items = []
    for hospital in hospitals:
        matched_vaccines = []
        lowest_price = None
        for hospital_vaccine in hospital.hospital_vaccines:
            if vaccine and vaccine.lower() not in hospital_vaccine.vaccine.name.lower():
                continue
            if min_price is not None and float(hospital_vaccine.price_per_dose) < min_price:
                continue
            if max_price is not None and float(hospital_vaccine.price_per_dose) > max_price:
                continue

            hv_response = HospitalVaccineResponse(
                id=hospital_vaccine.id,
                hospital_id=hospital.id,
                vaccine=VaccineResponse.model_validate(hospital_vaccine.vaccine),
                price_per_dose=hospital_vaccine.price_per_dose,
            )
            matched_vaccines.append(hv_response)
            if lowest_price is None or hospital_vaccine.price_per_dose < lowest_price:
                lowest_price = hospital_vaccine.price_per_dose

        if matched_vaccines:
            items.append(
                HospitalSearchItem(
                    id=hospital.id,
                    name=hospital.name,
                    address=hospital.address,
                    city=hospital.city,
                    pincode=hospital.pincode,
                    phone=hospital.phone,
                    lowest_price=lowest_price,
                    vaccines=matched_vaccines,
                )
            )

    return success_response(
        "Hospitals fetched successfully",
        HospitalSearchResponse(items=items, total=total, limit=limit, offset=offset),
    )


@router.get("/hospitals/{hospital_id}/availability", response_model=APIResponse[AvailabilityResponse])
async def hospital_availability(
    hospital_id: uuid.UUID,
    start_date: date | None = None,
    end_date: date | None = None,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    hospital_result = await db.execute(
        select(Hospital)
        .options(
            selectinload(Hospital.hospital_vaccines).selectinload(HospitalVaccine.vaccine),
        )
        .where(Hospital.id == hospital_id)
    )
    hospital = hospital_result.scalar_one_or_none()
    if hospital is None:
        raise HTTPException(status_code=404, detail="Hospital not found")

    start = start_date or date.today()
    end = end_date or (start + timedelta(days=6))
    if end < start:
        raise HTTPException(status_code=422, detail="end_date must be on or after start_date")

    slot_result = await db.execute(
        select(SlotCapacity)
        .options(
            joinedload(SlotCapacity.hospital_vaccine).joinedload(HospitalVaccine.vaccine),
        )
        .join(SlotCapacity.hospital_vaccine)
        .where(
            HospitalVaccine.hospital_id == hospital_id,
            SlotCapacity.date >= start,
            SlotCapacity.date <= end,
        )
        .order_by(SlotCapacity.date.asc())
    )
    slots = slot_result.scalars().unique().all()

    grouped: dict[date, list[AvailabilitySlotItem]] = defaultdict(list)
    for slot in slots:
        grouped[slot.date].append(
            AvailabilitySlotItem(
                slot_capacity_id=slot.id,
                hospital_vaccine_id=slot.hospital_vaccine.id,
                vaccine_id=slot.hospital_vaccine.vaccine.id,
                vaccine_name=slot.hospital_vaccine.vaccine.name,
                date=slot.date,
                total_slots=slot.total_slots,
                booked_slots=slot.booked_slots,
                available_slots=max(slot.total_slots - slot.booked_slots, 0),
                price_per_dose=slot.hospital_vaccine.price_per_dose,
            )
        )

    availability = []
    cursor = start
    while cursor <= end:
        availability.append(AvailabilityDayItem(date=cursor, slots=grouped.get(cursor, [])))
        cursor += timedelta(days=1)

    return success_response(
        "Hospital availability fetched successfully",
        AvailabilityResponse(
            hospital=HospitalResponse.model_validate(hospital),
            availability=availability,
        ),
    )


@router.get("/hospitals/{hospital_id}", response_model=APIResponse[HospitalDetailResponse])
async def hospital_detail(
    hospital_id: uuid.UUID,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Hospital)
        .options(selectinload(Hospital.hospital_vaccines).selectinload(HospitalVaccine.vaccine))
        .where(Hospital.id == hospital_id)
    )
    hospital = result.scalar_one_or_none()
    if hospital is None:
        raise HTTPException(status_code=404, detail="Hospital not found")

    vaccines = [
        HospitalVaccineResponse(
            id=hv.id,
            hospital_id=hospital.id,
            vaccine=VaccineResponse.model_validate(hv.vaccine),
            price_per_dose=hv.price_per_dose,
        )
        for hv in hospital.hospital_vaccines
    ]

    return success_response(
        "Hospital details fetched successfully",
        HospitalDetailResponse(
            **HospitalResponse.model_validate(hospital).model_dump(),
            vaccines=vaccines,
        ),
    )
