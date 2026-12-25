
from pymongo import AsyncMongoClient

from app.config import settings


client = None
db = None


async def connect_to_mongodb():

    global client, db

    client = AsyncMongoClient(settings.mongodb_uri)

    # Verify connectivity
    await client.admin.command("ping")

    db = client[settings.mongodb_db]

    print("MongoDB connected successfully!")


async def close_mongodb_connection():

    global client

    if client:
        await client.close()
        print("MongoDB connection closed!")


def get_database():
    if db is None:
        raise RuntimeError("MongoDB is not connected")

    return db

def get_client():
    if client is None:
        raise RuntimeError("MongoDB is not connected")

    return client