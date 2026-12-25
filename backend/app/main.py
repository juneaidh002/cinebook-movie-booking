from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database.connection import (
    connect_to_mongodb,
    close_mongodb_connection
)

from app.routes.movies import router as movie_router
from app.routes.shows import router as show_router
from app.routes.bookings import router as booking_router
from app.routes.analytics import router as analytics_router

from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):

    await connect_to_mongodb()

    yield

    await close_mongodb_connection()


app = FastAPI(
    title="CineBook API",
    description="Movie Booking Application",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(movie_router)
app.include_router(show_router)
app.include_router(booking_router)
app.include_router(analytics_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/")
async def root():

    return {
        "message": "Welcome to CineBook API",
        "status": "running"
    }


@app.get("/health")
async def health():

    return {
        "status": "healthy"
    }
from app.database.connection import get_database


@app.get("/db-check")
async def database_check():

    db = get_database()

    movie_count = await db.movies.count_documents({})

    return {
        "database": "connected",
        "movie_count": movie_count
    }