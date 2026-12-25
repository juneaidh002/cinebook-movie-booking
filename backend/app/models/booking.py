from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict


class BookingRequest(BaseModel):
    show_id: str
    user_id: str
    seats: list[str] = Field(min_length=1)

    model_config = ConfigDict(
        str_strip_whitespace=True
    )


class BookingResponse(BaseModel):
    booking_id: str
    show_id: str
    user_id: str
    seats: list[str]
    amount: float
    status: str
    created_at: datetime