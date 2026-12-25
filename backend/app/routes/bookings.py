
from fastapi import APIRouter, HTTPException

from app.database.connection import get_database
from app.models.booking import (
    BookingRequest,
    BookingResponse
)
from app.services.booking_service import create_booking


router = APIRouter(
    prefix="/bookings",
    tags=["Bookings"]
)


# --------------------------------
# 1. CREATE BOOKING
# --------------------------------

@router.post(
    "",
    response_model=BookingResponse,
    status_code=201
)
async def book_tickets(request: BookingRequest):

    booking = await create_booking(request)

    return BookingResponse(
        booking_id=booking["_id"],
        show_id=booking["show_id"],
        user_id=booking["user_id"],
        seats=booking["seats"],
        amount=booking["amount"],
        status=booking["status"],
        created_at=booking["created_at"]
    )


# --------------------------------
# 2. GET BOOKING BY ID
# --------------------------------

@router.get("/{booking_id}")
async def get_booking(booking_id: str):

    db = get_database()

    booking = await db.bookings.find_one({
        "_id": booking_id
    })

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    booking["booking_id"] = booking.pop("_id")

    return booking


# --------------------------------
# 3. GET USER BOOKINGS
# --------------------------------

@router.get("/user/{user_id}/all")
async def get_user_bookings(user_id: str):

    db = get_database()

    user = await db.users.find_one({
        "_id": user_id
    })

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    cursor = db.bookings.find({
        "user_id": user_id
    }).sort("created_at", -1)

    bookings = []

    async for booking in cursor:

        booking["booking_id"] = booking.pop("_id")

        bookings.append(booking)

    return bookings
