
import os

from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv("backend/.env")

client = MongoClient(os.getenv("MONGODB_URI"))
db = client[os.getenv("MONGODB_DB", "cinebook")]


show_validator = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "_id",
            "movie_id",
            "theater_id",
            "screen_id",
            "city",
            "start_time",
            "prices",
            "seats"
        ],
        "properties": {
            "_id": {"bsonType": "string"},
            "movie_id": {"bsonType": "string"},
            "theater_id": {"bsonType": "string"},
            "screen_id": {"bsonType": "string"},
            "city": {"bsonType": "string"},
            "start_time": {"bsonType": "date"},

            "prices": {
                "bsonType": "object",
                "required": ["PREMIUM", "REGULAR"],
                "properties": {
                    "PREMIUM": {
                        "bsonType": ["int", "double", "decimal"]
                    },
                    "REGULAR": {
                        "bsonType": ["int", "double", "decimal"]
                    }
                }
            },

            "seats": {
                "bsonType": "array",
                "items": {
                    "bsonType": "object",
                    "required": [
                        "seat",
                        "category",
                        "status"
                    ],
                    "properties": {
                        "seat": {"bsonType": "string"},
                        "category": {
                            "enum": ["PREMIUM", "REGULAR"]
                        },
                        "status": {
                            "enum": ["AVAILABLE", "BOOKED"]
                        }
                    }
                }
            }
        }
    }
}


booking_validator = {
    "$jsonSchema": {
        "bsonType": "object",
        "required": [
            "_id",
            "show_id",
            "user_id",
            "seats",
            "amount",
            "status",
            "created_at"
        ],
        "properties": {
            "_id": {"bsonType": "string"},
            "show_id": {"bsonType": "string"},
            "user_id": {"bsonType": "string"},
            "movie_id": {"bsonType": "string"},
            "movie_title": {"bsonType": "string"},
            "theater_name": {"bsonType": "string"},
            "city": {"bsonType": "string"},

            "seats": {
                "bsonType": "array",
                "minItems": 1,
                "items": {"bsonType": "string"}
            },

            "amount": {
                "bsonType": ["int", "long", "double", "decimal"],
                "minimum": 0
            },

            "status": {
                "enum": ["CONFIRMED", "CANCELLED"]
            },

            "created_at": {"bsonType": "date"}
        }
    }
}


def apply_validator(collection, validator):

    if collection not in db.list_collection_names():
        db.create_collection(collection)

    db.command({
        "collMod": collection,
        "validator": validator,
        "validationLevel": "strict",
        "validationAction": "error"
    })

    print(f"Validation applied: {collection}")


try:

    client.admin.command("ping")

    apply_validator("shows", show_validator)
    apply_validator("bookings", booking_validator)

    print("Schema validation completed!")

finally:
    client.close()
