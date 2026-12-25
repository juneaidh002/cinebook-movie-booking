import os

from pymongo import MongoClient,ASCENDING,DESCENDING
from dotenv import load_dotenv

load_dotenv("backend/.env")

client = MongoClient(os.getenv("MONGODB_URI"))
db = client[os.getenv("MONGODB_DB","cinebook")]

try:
    client.admin.command("ping")

    # Movies
    db.movies.create_index(
        [("cities",ASCENDING),("language",ASCENDING)],
        name="idx_movie_city_language"
    )

    db.movies.create_index(
         [("genres", ASCENDING)],
        name="idx_movie_genres"
    )

    # Theaters
    db.theaters.create_index(
         [("city", ASCENDING)],
        name="idx_theater_city"
    )

    # Shows
    db.shows.create_index(
        [
            ("city", ASCENDING),
            ("movie_id", ASCENDING),
            ("start_time", ASCENDING)
        ],
        name="idx_show_city_movie_time"
    )

    # Bookings
    db.bookings.create_index(
        [("user_id", ASCENDING), ("created_at", DESCENDING)],
        name="idx_booking_user_created"
    )

    db.bookings.create_index(
        [("show_id", ASCENDING)],
        name="idx_booking_show"
    )

    print("Indexes created successfully!")

    for collection_name in [
        "movies",
        "theaters",
        "shows",
        "bookings"
    ]:
        print(f"\n{collection_name}:")
        for index in db[collection_name].list_indexes():
            print(index["name"], index["key"])

finally:
    client.close()