# CineBook – MongoDB Database Design

## 1. Overview

CineBook uses MongoDB Atlas as its primary database.

The database is designed to support movie discovery, theater and show management, seat availability, ticket booking, and analytics.

The database follows a document-oriented data model. Related information is embedded where it supports efficient access and atomic updates, while independently managed entities are maintained in separate collections.

**Database name:** `cinebook`

## 2. Collections

The database contains five primary collections.

| Collection | Purpose |
|---|---|
| `movies` | Movie information and supported cities |
| `theaters` | Theater, screen and seating configuration |
| `users` | User information |
| `shows` | Show schedules, pricing and seat availability |
| `bookings` | Booking transactions and booking snapshots |

## 3. Collection Design

### 3.1 Movies Collection

Stores movie metadata and information about the cities where a movie is available.

Example document:

```json
{
  "_id": "MOV-DUNE2",
  "title": "Dune: Part Two",
  "language": "English",
  "genres": ["Sci-Fi", "Adventure"],
  "duration_min": 166,
  "certification": "UA",
  "release_date": "2024-03-01",
  "cities": ["Delhi", "Mumbai", "Bengaluru"]
}
```

**Design considerations:**

- Movie information is maintained independently.
- Genres and cities are stored as arrays.
- Movie IDs are referenced by show documents.
- Movie metadata can be retrieved without joining theater and booking information.

### 3.2 Theaters Collection

Stores theater details, screens and seating configuration.

Example document:

```json
{
  "_id": "THR-DEL-01",
  "name": "CineBook Delhi",
  "city": "Delhi",
  "screens": [
    {
      "screen_id": "SCR-1",
      "screen_name": "Screen 1",
      "rows": ["A", "B", "C", "D", "E"],
      "seats_per_row": 10
    }
  ]
}
```

**Design considerations:**

- Screen information is embedded within theater documents.
- Theater IDs are referenced by show documents.
- Screen configuration is stored with its parent theater because it belongs to that theater.

### 3.3 Users Collection

Stores user information.

Example document:

```json
{
  "_id": "USR-9032",
  "name": "Sample User",
  "email": "user@example.com",
  "phone": "9999999999"
}
```

**Design considerations:**

- Users are maintained independently.
- Booking documents reference users using `user_id`.
- User information is not repeatedly embedded into every booking.

The example is illustrative and does not represent an actual user record.

### 3.4 Shows Collection

Stores movie show schedules, theater information, pricing and seat availability.

The seats array is embedded inside each show document.

Example document:

```json
{
  "_id": "SHW-010001",
  "movie_id": "MOV-DUNE2",
  "theater_id": "THR-DEL-01",
  "screen_id": "SCR-1",
  "city": "Delhi",
  "start_time": "2027-01-05T10:30:00Z",
  "prices": {
    "PREMIUM": 450,
    "REGULAR": 300
  },
  "seats": [
    {
      "seat": "A1",
      "category": "PREMIUM",
      "status": "AVAILABLE"
    },
    {
      "seat": "A2",
      "category": "PREMIUM",
      "status": "BOOKED"
    },
    {
      "seat": "C1",
      "category": "REGULAR",
      "status": "AVAILABLE"
    }
  ]
}
```

**Design considerations:**

- Movie and theater information is referenced through IDs.
- Seat information is embedded within the show document.
- Seat status is maintained at the individual seat level.
- Seat pricing is defined at the show level by category.

### 3.5 Bookings Collection

Stores confirmed and cancelled booking records.

Example document:

```json
{
  "_id": "BKG-123456789abc",
  "show_id": "SHW-010001",
  "user_id": "USR-9032",
  "movie_id": "MOV-DUNE2",
  "movie_title": "Dune: Part Two",
  "theater_name": "CineBook Delhi",
  "city": "Delhi",
  "seats": ["A1", "A2"],
  "amount": 900,
  "status": "CONFIRMED",
  "created_at": "2026-12-25T14:30:00Z"
}
```

**Design considerations:**

- Each booking references a show and a user.
- Movie and theater snapshots preserve relevant information at booking time.
- The selected seat numbers are stored in the booking document.
- Booking status supports confirmed and cancelled states.
- Booking amount is stored to preserve the transaction value.

## 4. Embedding vs Referencing

The database design uses a combination of embedding and referencing.

| Relationship | Approach | Reason |
|---|---|---|
| Theater → Screens | Embedding | Screens belong to a theater |
| Show → Seats | Embedding | Supports atomic seat updates |
| Show → Movie | Referencing | Movies are independent entities |
| Show → Theater | Referencing | Theaters are independently maintained |
| Booking → User | Referencing | Users can have multiple bookings |
| Booking → Show | Referencing | Shows can have multiple bookings |
| Booking → Movie/Theater details | Snapshot fields | Preserves booking-time information |

### Why are seats embedded inside shows?

Seat availability is frequently accessed and updated during booking.

Embedding seats in the show document allows the application to check and update seat statuses within a single document.

MongoDB guarantees atomicity at the single-document level.

For multi-seat booking, the application also uses a MongoDB transaction to coordinate the seat update and booking insertion.

## 5. Database Relationships

The logical relationships are:

```mermaid
erDiagram
    MOVIES ||--o{ SHOWS : scheduled_for
    THEATERS ||--o{ SHOWS : hosts
    USERS ||--o{ BOOKINGS : creates
    SHOWS ||--o{ BOOKINGS : receives

    MOVIES {
        string _id
        string title
        string language
        array genres
    }

    THEATERS {
        string _id
        string name
        string city
    }

    USERS {
        string _id
        string name
        string email
    }

    SHOWS {
        string _id
        string movie_id
        string theater_id
        datetime start_time
        array seats
    }

    BOOKINGS {
        string _id
        string show_id
        string user_id
        array seats
        number amount
        string status
    }
```

The diagram represents logical relationships, not enforced relational foreign-key constraints.

## 6. Schema Validation

MongoDB collection validators are used to enforce document structure and data types.

Validation is configured using `$jsonSchema`.

The important validation requirements include:

### Shows

- Required identifiers and show information.
- Valid date type for `start_time`.
- Seat array with required seat number, category and status.
- Seat status restricted to `AVAILABLE` or `BOOKED`.

### Bookings

- Required booking, show and user identifiers.
- Required seat array and booking amount.
- Booking status restricted to `CONFIRMED` or `CANCELLED`.
- Date type validation for `created_at`.

The validators use `validationAction: "error"` to reject documents that violate the configured rules.

## 7. Index Design

Indexes are created to support common application queries.

| Collection | Index | Purpose |
|---|---|---|
| movies | `{cities: 1, language: 1}` | Movie filtering by city and language |
| movies | `{genres: 1}` | Genre-based movie filtering |
| theaters | `{city: 1}` | Theater lookup by city |
| shows | `{city: 1, movie_id: 1, start_time: 1}` | Show filtering by city, movie and time |
| bookings | `{user_id: 1, created_at: -1}` | Retrieve user bookings by date |
| bookings | `{show_id: 1}` | Retrieve bookings associated with a show |

The indexes are created using a dedicated database initialization script.

Index effectiveness should be verified using MongoDB `explain()` rather than assumed from index creation alone.

## 8. Booking Consistency and Seat Reservation

One of the main database challenges is preventing multiple users from booking the same seat.

CineBook addresses this using conditional seat updates and MongoDB transactions.

### Booking Process

1. Validate the user and show.
2. Check whether requested seats exist.
3. Check whether all requested seats are available.
4. Calculate the total booking amount.
5. Start a MongoDB transaction.
6. Update the requested seats only if all are still available.
7. Insert the booking document.
8. Commit the transaction.

### Conditional Update

The seat update uses a condition that verifies all requested seats remain available.

If the number of matching available seats does not equal the number requested, the operation is rejected.

### Transaction Behaviour

The seat update and booking insertion are performed within one transaction.

This prevents a partial booking where seats are reserved but the corresponding booking record is not inserted.

If the transaction fails, MongoDB rolls back the changes.

## 9. Data Initialization

The project uses scripts to initialize and prepare the database.

| Script | Responsibility |
|---|---|
| `create_database.py` | Database initialization |
| `seed_data.py` | Insert sample movies, theaters, users and shows |
| `validation.py` | Configure collection validation |
| `create_indexes.py` | Create indexes |

The seed script uses insert-only initialization behaviour so that rerunning it does not reset existing seat statuses.

## 10. Conclusion

The CineBook database design combines embedded documents, references, schema validation, indexes and transactions.

Embedding seats within show documents supports efficient seat availability management, while separate collections maintain independently managed entities.

MongoDB transactions coordinate seat reservation and booking insertion to maintain consistency during booking operations.

This design provides the database foundation for the application's booking workflow and future event-driven integration.