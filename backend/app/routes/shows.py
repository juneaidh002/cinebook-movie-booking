
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, HTTPException, Query

from app.database.connection import get_database
from app.models.show import (
    ShowResponse,
    SeatAvailabilityResponse,
    SeatResponse
)


router = APIRouter(tags=["Shows"])


# --------------------------------
# 1. GET SHOWS FOR A MOVIE
# --------------------------------

@router.get(
    "/movies/{movie_id}/shows",
    response_model=list[ShowResponse]
)
async def get_movie_shows(
    movie_id: str,
    city: Optional[str] = None,
    date: Optional[str] = Query(
        None,
        description="Date format: YYYY-MM-DD"
    )
):

    db = get_database()

    # Verify movie exists
    movie = await db.movies.find_one({
        "_id": movie_id
    })

    if not movie:
        raise HTTPException(
            status_code=404,
            detail="Movie not found"
        )

    filters = {
        "movie_id": movie_id
    }

    if city:
        filters["city"] = city

    if date:
        try:
            from datetime import datetime, timezone, timedelta

            selected_date = datetime.strptime(
                date, "%Y-%m-%d"
            ).replace(tzinfo=timezone.utc)

            next_date = selected_date + timedelta(days=1)

            filters["start_time"] = {
                "$gte": selected_date,
                "$lt": next_date
            }

        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid date. Use YYYY-MM-DD"
            )

    cursor = db.shows.find(
        filters,
        {
            "seats": 0
        }
    ).sort("start_time", 1)

    shows = []

    async for show in cursor:

        shows.append(
            ShowResponse(
                id=show["_id"],
                movie_id=show["movie_id"],
                theater_id=show["theater_id"],
                screen_id=show["screen_id"],
                city=show["city"],
                start_time=show["start_time"],
                prices=show["prices"]
            )
        )

    return shows


# --------------------------------
# 2. GET SEAT AVAILABILITY
# --------------------------------

@router.get(
    "/shows/{show_id}/seats",
    response_model=SeatAvailabilityResponse
)
async def get_seat_availability(show_id: str):

    db = get_database()

    show = await db.shows.find_one(
        {"_id": show_id},
        {"seats": 1}
    )

    if not show:
        raise HTTPException(
            status_code=404,
            detail="Show not found"
        )

    seats = show.get("seats", [])

    available = sum(
        1 for seat in seats
        if seat["status"] == "AVAILABLE"
    )

    booked = sum(
        1 for seat in seats
        if seat["status"] == "BOOKED"
    )

    return SeatAvailabilityResponse(
        show_id=show_id,
        total_seats=len(seats),
        available_seats=available,
        booked_seats=booked,
        seats=[
            SeatResponse(**seat)
            for seat in seats
        ]
    )
