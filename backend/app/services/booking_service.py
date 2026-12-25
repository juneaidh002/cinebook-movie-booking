
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import HTTPException
from pymongo import ReturnDocument

from app.database.connection import get_database, get_client


async def create_booking(request):

    db = get_database()

    # 1. Validate duplicate seat selection
    if len(request.seats) != len(set(request.seats)):
        raise HTTPException(
            status_code=400,
            detail="Duplicate seats are not allowed"
        )

    booking_id = f"BKG-{uuid4().hex[:12]}"

    async def booking_transaction(session):

        # 2. Verify user exists
        user = await db.users.find_one(
            {"_id": request.user_id},
            session=session
        )

        if not user:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        # 3. Retrieve show and seat information
        show = await db.shows.find_one(
            {"_id": request.show_id},
            session=session
        )

        if not show:
            raise HTTPException(
                status_code=404,
                detail="Show not found"
            )

        # 4. Validate requested seats
        seat_map = {
            seat["seat"]: seat
            for seat in show["seats"]
        }

        for seat_id in request.seats:

            if seat_id not in seat_map:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid seat: {seat_id}"
                )

            if seat_map[seat_id]["status"] != "AVAILABLE":
                raise HTTPException(
                    status_code=409,
                    detail=f"Seat {seat_id} is not available"
                )

        # 5. Calculate booking amount
        amount = sum(
            show["prices"][seat_map[seat_id]["category"]]
            for seat_id in request.seats
        )

        # 6. Atomically reserve ALL requested seats
        update_result = await db.shows.update_one(
            {
                "_id": request.show_id,

                "$expr": {
                    "$eq": [
                        {
                            "$size": {
                                "$filter": {
                                    "input": "$seats",
                                    "as": "seat",
                                    "cond": {
                                        "$and": [
                                            {
                                                "$in": [
                                                    "$$seat.seat",
                                                    request.seats
                                                ]
                                            },
                                            {
                                                "$eq": [
                                                    "$$seat.status",
                                                    "AVAILABLE"
                                                ]
                                            }
                                        ]
                                    }
                                }
                            }
                        },
                        len(request.seats)
                    ]
                }
            },
            {
                "$set": {
                    "seats.$[seat].status": "BOOKED"
                }
            },
            array_filters=[
                {
                    "seat.seat": {
                        "$in": request.seats
                    }
                }
            ],
            session=session
        )

        if update_result.modified_count != 1:
            raise HTTPException(
                status_code=409,
                detail="One or more seats are no longer available"
            )

        # 7. Create booking document
        created_at = datetime.now(timezone.utc)

        booking = {
            "_id": booking_id,
            "show_id": request.show_id,
            "user_id": request.user_id,

            "movie_id": show["movie_id"],
            "movie_title": (
                await db.movies.find_one(
                    {"_id": show["movie_id"]},
                    {"title": 1},
                    session=session
                )
            )["title"],

            "theater_name": (
                await db.theaters.find_one(
                    {"_id": show["theater_id"]},
                    {"name": 1},
                    session=session
                )
            )["name"],

            "city": show["city"],
            "seats": request.seats,
            "amount": amount,
            "status": "CONFIRMED",
            "created_at": created_at
        }

        await db.bookings.insert_one(
            booking,
            session=session
        )

        return booking

    # 8. Execute transaction
    async with get_client().start_session() as session:

        booking = await session.with_transaction(
            booking_transaction
        )

    return booking
