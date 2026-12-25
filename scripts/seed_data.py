
import os
from datetime import datetime, timezone

from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv("backend/.env")

client = MongoClient(os.getenv("MONGODB_URI"))
db = client[os.getenv("MONGODB_DB", "cinebook")]


# -----------------------------
# 1. MOVIES
# -----------------------------

movies = [
    {
        "_id": "MOV-DUNE2",
        "title": "Dune: Part Two",
        "language": "English",
        "genres": ["Sci-Fi", "Adventure"],
        "duration_min": 166,
        "certification": "UA",
        "release_date": "2024-03-01",
        "cities": ["Delhi", "Mumbai", "Bengaluru"]
    },
    {
        "_id": "MOV-INTER",
        "title": "Interstellar",
        "language": "English",
        "genres": ["Sci-Fi", "Drama"],
        "duration_min": 169,
        "certification": "UA",
        "release_date": "2014-11-07",
        "cities": ["Delhi", "Mumbai", "Bengaluru"]
    },
    {
        "_id": "MOV-JAWAN",
        "title": "Jawan",
        "language": "Hindi",
        "genres": ["Action", "Thriller"],
        "duration_min": 169,
        "certification": "UA",
        "release_date": "2023-09-07",
        "cities": ["Delhi", "Mumbai", "Bengaluru"]
    },
    {
        "_id": "MOV-AVTR",
        "title": "Avatar: The Way of Water",
        "language": "English",
        "genres": ["Sci-Fi", "Action"],
        "duration_min": 192,
        "certification": "UA",
        "release_date": "2022-12-16",
        "cities": ["Delhi", "Mumbai", "Bengaluru"]
    }
]


# -----------------------------
# 2. THEATERS
# -----------------------------

theaters = [
    {
        "_id": "THR-DEL-01",
        "name": "Downtown Cineplex",
        "city": "Delhi",
        "screens": [
            {
                "screen_id": "SCR-1",
                "name": "Audi 1",
                "rows": ["A", "B", "C", "D", "E"],
                "seats_per_row": 10,
                "categories": {
                    "A-B": "PREMIUM",
                    "C-E": "REGULAR"
                }
            }
        ]
    },
    {
        "_id": "THR-MUM-01",
        "name": "Galaxy Cinemas",
        "city": "Mumbai",
        "screens": [
            {
                "screen_id": "SCR-1",
                "name": "Audi 1",
                "rows": ["A", "B", "C", "D", "E"],
                "seats_per_row": 10,
                "categories": {
                    "A-B": "PREMIUM",
                    "C-E": "REGULAR"
                }
            }
        ]
    },
    {
        "_id": "THR-BLR-01",
        "name": "Royal Multiplex",
        "city": "Bengaluru",
        "screens": [
            {
                "screen_id": "SCR-1",
                "name": "Audi 1",
                "rows": ["A", "B", "C", "D", "E"],
                "seats_per_row": 10,
                "categories": {
                    "A-B": "PREMIUM",
                    "C-E": "REGULAR"
                }
            }
        ]
    }
]


# -----------------------------
# 3. USERS
# -----------------------------

users = [
    {
        "_id": "USR-9032",
        "name": "Rahul Sharma",
        "email": "rahul@example.com",
        "phone": "9876543210"
    },
    {
        "_id": "USR-9033",
        "name": "Priya Kumar",
        "email": "priya@example.com",
        "phone": "9876543211"
    },
    {
        "_id": "USR-9034",
        "name": "Arjun Rao",
        "email": "arjun@example.com",
        "phone": "9876543212"
    },
    {
        "_id": "USR-9035",
        "name": "Sneha Reddy",
        "email": "sneha@example.com",
        "phone": "9876543213"
    },
    {
        "_id": "USR-9036",
        "name": "Karan Mehta",
        "email": "karan@example.com",
        "phone": "9876543214"
    }
]


# -----------------------------
# 4. GENERATE SEAT LAYOUT
# -----------------------------

def generate_seats():

    seats = []

    rows = ["A", "B", "C", "D", "E"]

    for row in rows:

        category = (
            "PREMIUM"
            if row in ["A", "B"]
            else "REGULAR"
        )

        for number in range(1, 11):

            seats.append({
                "seat": f"{row}{number}",
                "category": category,
                "status": "AVAILABLE"
            })

    return seats


# -----------------------------
# 5. SHOWS
# -----------------------------

theater_configs = [
    ("THR-DEL-01", "Delhi"),
    ("THR-MUM-01", "Mumbai"),
    ("THR-BLR-01", "Bengaluru")
]

movie_ids = [
    "MOV-DUNE2",
    "MOV-INTER",
    "MOV-JAWAN",
    "MOV-AVTR"
]

shows = []

for theater_index, (theater_id, city) in enumerate(
    theater_configs
):

    for show_index in range(4):

        movie_id = movie_ids[show_index]

        day = 5 + show_index

        hour = [10, 13, 17, 20][show_index]

        show = {
            "_id": f"SHW-{theater_index + 1:02d}{show_index + 1:04d}",

            "movie_id": movie_id,
            "theater_id": theater_id,
            "screen_id": "SCR-1",

            "city": city,

            "start_time": datetime(
                2027, 1, day,
                hour, 30,
                tzinfo=timezone.utc
            ),

            "prices": {
                "PREMIUM": 450,
                "REGULAR": 300
            },

            "seats": generate_seats()
        }

        shows.append(show)


# -----------------------------
# 6. INSERT DATA
# -----------------------------

def seed_collection(collection_name, documents):

    collection = db[collection_name]

    inserted = 0
    existing = 0

    for document in documents:

        result = collection.update_one(
            {"_id": document["_id"]},
            {"$setOnInsert": document},
            upsert=True
        )

        if result.upserted_id is not None:
            inserted += 1
        else:
            existing += 1

    print(
        f"{collection_name}: "
        f"{inserted} inserted, "
        f"{existing} already existed"
    )


try:

    client.admin.command("ping")

    seed_collection("movies", movies)
    seed_collection("theaters", theaters)
    seed_collection("users", users)
    seed_collection("shows", shows)

    print("\nSeed process completed!")

    print("\nCollection counts:")

    for name in [
        "movies",
        "theaters",
        "users",
        "shows",
        "bookings"
    ]:
        print(name, db[name].count_documents({}))

finally:
    client.close()
