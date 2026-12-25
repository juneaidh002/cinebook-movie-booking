# CineBook – Backend API Documentation

## 1. Overview

The CineBook backend is developed using Python and FastAPI.

It exposes REST APIs for movie discovery, show management, seat availability, ticket booking and analytics.

The backend communicates with MongoDB Atlas using PyMongo's asynchronous client.

### Base URL

```text
http://127.0.0.1:8000
```

### Interactive API Documentation

FastAPI automatically generates Swagger UI documentation.

```text
http://127.0.0.1:8000/docs
```

## 2. API Modules

| Module | Responsibility |
|---|---|
| Movies | Retrieve and filter movies |
| Shows | Retrieve show schedules and seat availability |
| Bookings | Create and retrieve bookings |
| Analytics | Generate booking and revenue analytics |

## 3. Movie APIs

### 3.1 Retrieve Movies

**Endpoint**

```http
GET /movies/
```

**Description**

Retrieves movies with optional filtering by city, language and genre.

**Query Parameters**

| Parameter | Type | Required | Description |
|---|---|---|---|
| city | string | No | Filter by city |
| language | string | No | Filter by language |
| genre | string | No | Filter by genre |

**Example Request**

```http
GET /movies/?city=Delhi&language=English
```

**Example Response**

```json
[
  {
    "id": "MOV-DUNE2",
    "title": "Dune: Part Two",
    "language": "English",
    "genres": ["Sci-Fi", "Adventure"],
    "duration_min": 166,
    "certification": "UA",
    "release_date": "2024-03-01",
    "cities": ["Delhi", "Mumbai", "Bengaluru"]
  }
]
```

### 3.2 Retrieve Movie by ID

**Endpoint**

```http
GET /movies/{movie_id}
```

**Description**

Retrieves the details of an individual movie.

**Example Request**

```http
GET /movies/MOV-DUNE2
```

**Possible Responses**

- `200 OK` – Movie found.
- `404 Not Found` – Movie does not exist.

## 4. Show APIs

### 4.1 Retrieve Shows for a Movie

**Endpoint**

```http
GET /movies/{movie_id}/shows
```

**Description**

Retrieves available show schedules for a selected movie.

**Query Parameters**

| Parameter | Type | Required | Description |
|---|---|---|---|
| city | string | No | Filter shows by city |
| date | date | No | Filter shows by date (`YYYY-MM-DD`) |

**Example Request**

```http
GET /movies/MOV-DUNE2/shows?city=Delhi
```

**Example Response**

```json
[
  {
    "id": "SHW-010001",
    "movie_id": "MOV-DUNE2",
    "theater_id": "THR-DEL-01",
    "screen_id": "SCR-1",
    "city": "Delhi",
    "start_time": "2027-01-05T10:30:00Z",
    "prices": {
      "PREMIUM": 450,
      "REGULAR": 300
    }
  }
]
```

### 4.2 Retrieve Seat Availability

**Endpoint**

```http
GET /shows/{show_id}/seats
```

**Description**

Retrieves the seat layout and current availability for a selected show.

**Example Request**

```http
GET /shows/SHW-010001/seats
```

**Example Response**

```json
{
  "show_id": "SHW-010001",
  "total_seats": 50,
  "available_seats": 48,
  "booked_seats": 2,
  "seats": [
    {
      "seat": "A1",
      "category": "PREMIUM",
      "status": "BOOKED"
    },
    {
      "seat": "A2",
      "category": "PREMIUM",
      "status": "BOOKED"
    },
    {
      "seat": "A3",
      "category": "PREMIUM",
      "status": "AVAILABLE"
    }
  ]
}
```

The response values are illustrative.

## 5. Booking APIs

### 5.1 Create a Booking

**Endpoint**

```http
POST /bookings
```

**Description**

Creates a booking for one or more seats.

**Request Body**

```json
{
  "show_id": "SHW-010001",
  "user_id": "USR-9032",
  "seats": ["A1", "A2"]
}
```

**Request Fields**

| Field | Type | Required | Description |
|---|---|---|---|
| show_id | string | Yes | Selected show identifier |
| user_id | string | Yes | User identifier |
| seats | array of strings | Yes | Requested seat numbers |

**Example Successful Response**

```json
{
  "booking_id": "BKG-123456789abc",
  "show_id": "SHW-010001",
  "user_id": "USR-9032",
  "seats": ["A1", "A2"],
  "amount": 900,
  "status": "CONFIRMED",
  "created_at": "2026-12-25T14:30:00Z"
}
```

**HTTP Status**

- `201 Created` – Booking successfully created.
- `400 Bad Request` – Invalid seat selection or duplicate seats.
- `404 Not Found` – User or show does not exist.
- `409 Conflict` – Requested seat is already booked or unavailable.

### 5.2 Retrieve Booking Details

**Endpoint**

```http
GET /bookings/{booking_id}
```

**Description**

Retrieves an individual booking using its booking ID.

**Example Request**

```http
GET /bookings/BKG-123456789abc
```

**Possible Responses**

- `200 OK` – Booking found.
- `404 Not Found` – Booking does not exist.

### 5.3 Retrieve User Bookings

**Endpoint**

```http
GET /bookings/user/{user_id}/all
```

**Description**

Retrieves bookings associated with a user, ordered by creation date.

**Example Request**

```http
GET /bookings/user/USR-9032/all
```

## 6. Analytics APIs

Analytics endpoints use MongoDB aggregation pipelines.

### 6.1 Revenue per Movie

**Endpoint**

```http
GET /analytics/revenue-per-movie
```

Calculates total revenue and booking count for each movie using confirmed bookings.

**Example Response**

```json
[
  {
    "movie_id": "MOV-DUNE2",
    "movie_title": "Dune: Part Two",
    "total_revenue": 1800,
    "total_bookings": 2
  }
]
```

### 6.2 Show Occupancy

**Endpoint**

```http
GET /analytics/show-occupancy
```

Calculates occupancy using the current seat status stored in each show document.

Formula:

```text
Occupancy Rate =
(Booked Seats / Total Seats) * 100
```

### 6.3 Top Movies

**Endpoint**

```http
GET /analytics/top-movies?limit=5
```

Ranks movies based on total tickets sold, with total revenue used as the secondary sorting criterion.

### 6.4 Peak Show Slots

**Endpoint**

```http
GET /analytics/peak-show-slots
```

Groups confirmed bookings by show hour and minute to identify popular show timings.

The current aggregation uses UTC for time grouping.

## 7. Booking Transaction Flow

The booking workflow is designed to prevent duplicate seat reservations and partial booking operations.

### Processing Steps

1. Receive the booking request.
2. Validate the requested seats.
3. Verify the user and show.
4. Check seat availability.
5. Calculate the total booking amount.
6. Start a MongoDB transaction.
7. Perform a conditional seat update.
8. Insert the booking record.
9. Commit the transaction.

### Transaction Consistency

The seat update and booking insertion occur within the same MongoDB transaction.

If the requested seats are no longer available, the operation fails.

If the transaction fails, changes made within the transaction are rolled back.

## 8. Error Handling

| HTTP Status | Meaning | Typical Scenario |
|---|---|---|
| 200 | OK | Successful retrieval |
| 201 | Created | Booking successfully created |
| 400 | Bad Request | Invalid seat selection |
| 404 | Not Found | Movie, show, user or booking not found |
| 409 | Conflict | Seat already reserved |
| 422 | Unprocessable Entity | Invalid request body |
| 500 | Internal Server Error | Unexpected application error |

## 9. Testing the APIs

The APIs can be tested through:

- FastAPI Swagger UI.
- cURL.
- Postman.

### Example cURL Request

```bash
curl -X POST "http://127.0.0.1:8000/bookings" \
  -H "Content-Type: application/json" \
  -d '{"show_id":"SHW-010001","user_id":"USR-9032","seats":["A1","A2"]}'
```

Use seats that are currently available when testing a successful booking.

## 10. Conclusion

The CineBook backend provides REST APIs for movie discovery, show management, seat availability, ticket booking and analytics.

FastAPI handles asynchronous request processing, while MongoDB Atlas provides persistent storage, aggregation capabilities and transaction support.

The API layer provides the foundation for the React frontend and the planned Kafka CDC integration.