
from datetime import datetime
from pydantic import BaseModel


class ShowResponse(BaseModel):
    id: str
    movie_id: str
    theater_id: str
    screen_id: str
    city: str
    start_time: datetime
    prices: dict


class SeatResponse(BaseModel):
    seat: str
    category: str
    status: str


class SeatAvailabilityResponse(BaseModel):
    show_id: str
    total_seats: int
    available_seats: int
    booked_seats: int
    seats: list[SeatResponse]
