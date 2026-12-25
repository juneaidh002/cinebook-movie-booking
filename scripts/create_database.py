import os

from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv("backend/.env")

MONGODB_URI = os.getenv("MONGODB_URI")
DATABASE_NAME = os.getenv("MONGODB_DB")

client = MongoClient(MONGODB_URI)

try:
    client.admin.command("ping")

    print("MongoDB connection successful!")

    db = client[DATABASE_NAME]

    collections = [
        "movies",
        "theaters",
        "shows",
        "users",
        "bookings"
    ]

    existing = db.list_collection_names()

    for collection in collections:
        if collection not in existing:
            db.create_collection(collection)
            print(f"Created collection: {collection}")
        else:
            print(f"Collection already exists: {collection}")
    print("\n Database: ", DATABASE_NAME)
    print("Collections: ",db.list_collection_names())
finally:
    client.close()