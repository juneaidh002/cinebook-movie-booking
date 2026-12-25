
from fastapi import APIRouter, HTTPException, Query
from typing import Optional

from app.database.connection import get_database
from app.models.movie import MovieResponse


router = APIRouter(
    prefix="/movies",
    tags=["Movies"]
)


@router.get("/", response_model=list[MovieResponse])
async def get_movies(
    city: Optional[str] = Query(None),
    language: Optional[str] = Query(None),
    genre: Optional[str] = Query(None)
):

    db = get_database()

    # Build MongoDB filter dynamically
    filters = {}

    if city:
        filters["cities"] = city

    if language:
        filters["language"] = language

    if genre:
        filters["genres"] = genre

    cursor = db.movies.find(filters)

    movies = []

    async for movie in cursor:

        movies.append(
            MovieResponse(
                id=movie["_id"],
                title=movie["title"],
                language=movie["language"],
                genres=movie["genres"],
                duration_min=movie["duration_min"],
                certification=movie["certification"],
                release_date=movie["release_date"],
                cities=movie["cities"]
            )
        )

    return movies


@router.get("/{movie_id}", response_model=MovieResponse)
async def get_movie(movie_id: str):

    db = get_database()

    movie = await db.movies.find_one({
        "_id": movie_id
    })

    if movie is None:
        raise HTTPException(
            status_code=404,
            detail="Movie not found"
        )

    return MovieResponse(
        id=movie["_id"],
        title=movie["title"],
        language=movie["language"],
        genres=movie["genres"],
        duration_min=movie["duration_min"],
        certification=movie["certification"],
        release_date=movie["release_date"],
        cities=movie["cities"]
    )
