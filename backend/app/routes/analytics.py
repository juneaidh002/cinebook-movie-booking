
from fastapi import APIRouter
from app.services.analytics_service import (
    get_revenue_per_movie,
    get_show_occupancy,
    get_top_movies,
    get_peak_show_slots
)

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)


@router.get("/revenue-per-movie")
async def revenue_per_movie():
    return await get_revenue_per_movie()

@router.get("/show-occupancy")
async def show_occupancy():
    return await get_show_occupancy()

@router.get("/top-movies")
async def top_movies(limit: int = 5):
    return await get_top_movies(limit)

@router.get("/peak-show-slots")
async def peak_show_slots():
    return await get_peak_show_slots()