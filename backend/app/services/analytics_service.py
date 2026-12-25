from app.database.connection import get_database

async def get_revenue_per_movie():
    db = get_database()

    pipeline = [
        {
            "$match": {
                "status": "CONFIRMED"
            }
        },
        {
            "$group": {
                 "_id": "$movie_id",
                "movie_title": {"$first": "$movie_title"},
                "total_revenue": {"$sum": "$amount"},
                "total_bookings": {"$sum": 1}
            }
        },
        {
            "$sort": {
                "total_revenue": -1
            }
        },
         {
            "$project": {
                "_id": 0,
                "movie_id": "$_id",
                "movie_title": 1,
                "total_revenue": 1,
                "total_bookings": 1
            }
        }
    ]
    cursor = await db.bookings.aggregate(pipeline)
    results = await cursor.to_list(length=None)

    return results


async def get_show_occupancy():
    db = get_database()

    pipeline = [
        {
            "$project": {
                "show_id": "$_id",
                "movie_id": 1,
                "city": 1,
                "start_time": 1,
                "total_seats": {"$size": "$seats"},
                "booked_seats": {
                    "$size": {
                        "$filter": {
                            "input": "$seats",
                            "as": "seat",
                            "cond": {
                                "$eq": ["$$seat.status", "BOOKED"]
                            }
                        }
                    }
                }
            }
        },
        {
            "$addFields": {
                "occupancy_rate": {
                    "$cond": [
                        {"$gt": ["$total_seats", 0]},
                        {
                            "$multiply": [
                                {
                                    "$divide": [
                                        "$booked_seats",
                                        "$total_seats"
                                    ]
                                },
                                100
                            ]
                        },
                        0
                    ]
                }
            }
        },
        {
            "$sort": {
                "occupancy_rate": -1
            }
        }
    ]

    cursor = await db.shows.aggregate(pipeline)
    return await cursor.to_list(length=None)


async def get_top_movies(limit: int = 5):
    db = get_database()

    pipeline = [
        {
            "$match": {
                "status": "CONFIRMED"
            }
        },
        {
            "$group": {
                "_id": "$movie_id",
                "movie_title": {"$first": "$movie_title"},
                "total_bookings": {"$sum": 1},
                "total_tickets": {
                    "$sum": {"$size": "$seats"}
                },
                "total_revenue": {"$sum": "$amount"}
            }
        },
        {
            "$sort": {
                "total_tickets": -1,
                "total_revenue": -1
            }
        },
        {
            "$limit": limit
        },
        {
            "$project": {
                "_id": 0,
                "movie_id": "$_id",
                "movie_title": 1,
                "total_bookings": 1,
                "total_tickets": 1,
                "total_revenue": 1
            }
        }
    ]

    cursor = await db.bookings.aggregate(pipeline)
    return await cursor.to_list(length=None)


async def get_peak_show_slots():
    db = get_database()

    pipeline = [
        {
            "$match": {
                "status": "CONFIRMED"
            }
        },
        {
            "$lookup": {
                "from": "shows",
                "localField": "show_id",
                "foreignField": "_id",
                "as": "show"
            }
        },
        {
            "$unwind": "$show"
        },
        {
            "$group": {
                "_id": {
                    "hour": {
                        "$hour": {
                            "date": "$show.start_time",
                            "timezone": "UTC"
                        }
                    },
                    "minute": {
                        "$minute": {
                            "date": "$show.start_time",
                            "timezone": "UTC"
                        }
                    }
                },
                "total_bookings": {"$sum": 1},
                "total_tickets": {
                    "$sum": {"$size": "$seats"}
                },
                "total_revenue": {"$sum": "$amount"}
            }
        },
        {
            "$project": {
                "_id": 0,
                "show_time": {
                    "$concat": [
                        {
                            "$cond": [
                                {"$lt": ["$_id.hour", 10]},
                                {"$concat": ["0", {"$toString": "$_id.hour"}]},
                                {"$toString": "$_id.hour"}
                            ]
                        },
                        ":",
                        {
                            "$cond": [
                                {"$lt": ["$_id.minute", 10]},
                                {"$concat": ["0", {"$toString": "$_id.minute"}]},
                                {"$toString": "$_id.minute"}
                            ]
                        }
                    ]
                },
                "total_bookings": 1,
                "total_tickets": 1,
                "total_revenue": 1
            }
        },
        {
            "$sort": {
                "total_tickets": -1,
                "total_revenue": -1
            }
        }
    ]

    cursor = await db.bookings.aggregate(pipeline)
    return await cursor.to_list(length=None)

