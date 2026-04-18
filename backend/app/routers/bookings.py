import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.middleware.auth import get_current_user
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingListResponse, BookingModify, BookingResponse
from app.schemas.common import APIResponse
from app.services.booking_service import cancel_booking, create_booking, get_my_bookings, modify_booking
from app.utils.responses import success_response


router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.post("", response_model=APIResponse[BookingResponse], status_code=201)
async def create_booking_route(
    payload: BookingCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    booking = await create_booking(db, current_user, payload)
    return success_response("Booking created successfully", booking)


@router.get("/my", response_model=APIResponse[BookingListResponse])
async def my_bookings(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    items = await get_my_bookings(db, current_user)
    return success_response("Bookings fetched successfully", BookingListResponse(items=items))


@router.patch("/{booking_id}/cancel", response_model=APIResponse[BookingResponse])
async def cancel_booking_route(
    booking_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    booking = await cancel_booking(db, current_user, booking_id)
    return success_response("Booking cancelled successfully", booking)


@router.patch("/{booking_id}/modify", response_model=APIResponse[BookingResponse])
async def modify_booking_route(
    booking_id: uuid.UUID,
    payload: BookingModify,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    booking = await modify_booking(db, current_user, booking_id, payload)
    return success_response("Booking modified successfully", booking)
