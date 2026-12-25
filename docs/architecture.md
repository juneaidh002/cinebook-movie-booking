# CineBook – System Architecture

## 1. Overview

CineBook follows a layered full-stack architecture consisting of a React frontend, FastAPI backend, and MongoDB Atlas database.

The architecture separates presentation, application logic, and data persistence. This makes the application easier to maintain, extend, and integrate with event-driven components.

Kafka CDC is planned as a subsequent integration.

## 2. Current System Architecture

```mermaid
flowchart TB
    U[User]

    subgraph Frontend
        UI[React + Vite]
        API_CLIENT[Fetch API Client]
    end

    subgraph Backend
        FASTAPI[FastAPI Application]
        MOVIE[Movie Routes]
        SHOW[Show Routes]
        BOOKING[Booking Routes]
        ANALYTICS[Analytics Routes]
        SERVICE[Application Services]
    end

    subgraph Database
        ATLAS[(MongoDB Atlas)]
        MOVIES[movies]
        THEATERS[theaters]
        USERS[users]
        SHOWS[shows]
        BOOKINGS[bookings]
    end

    U --> UI
    UI --> API_CLIENT
    API_CLIENT --> FASTAPI

    FASTAPI --> MOVIE
    FASTAPI --> SHOW
    FASTAPI --> BOOKING
    FASTAPI --> ANALYTICS

    MOVIE --> SERVICE
    SHOW --> SERVICE
    BOOKING --> SERVICE
    ANALYTICS --> SERVICE

    SERVICE --> ATLAS

    ATLAS --> MOVIES
    ATLAS --> THEATERS
    ATLAS --> USERS
    ATLAS --> SHOWS
    ATLAS --> BOOKINGS
```

## 3. Frontend Layer

**Technology:** React, Vite, JavaScript, CSS.

Responsibilities:

- Display available movies.
- Allow users to explore movie shows.
- Display seat availability.
- Enable seat selection.
- Submit booking requests.
- Display booking confirmation.

The frontend communicates with FastAPI through HTTP REST API requests.

## 4. Backend Layer

**Technology:** Python, FastAPI, PyMongo Async.

The backend contains four main functional areas.

### 4.1 Movie Management

Responsible for retrieving movie information and applying filters such as city, language, and genre.

### 4.2 Show Management

Responsible for retrieving movie show schedules and checking seat availability.

### 4.3 Booking Management

Responsible for validating booking requests, calculating ticket amounts, reserving seats, and storing booking information.

MongoDB transactions and conditional updates are used to support atomic booking operations.

### 4.4 Analytics

Uses MongoDB aggregation pipelines to calculate:

- Revenue per movie.
- Show occupancy.
- Top movies.
- Peak show timings.

## 5. Database Layer

**Technology:** MongoDB Atlas.

The application uses five collections:

| Collection | Responsibility |
|---|---|
| movies | Stores movie metadata |
| theaters | Stores theater and screen details |
| users | Stores user information |
| shows | Stores show schedules, prices, and seat availability |
| bookings | Stores booking transactions and booking snapshots |

### Seat Availability

Seat information is embedded within the show document.

This design allows seat availability to be checked and updated in the context of a single show document.

### Booking Consistency

A booking operation updates the requested seats and inserts a booking record within a MongoDB transaction.

This ensures that both operations succeed together or are rolled back together.

## 6. Target Architecture – Kafka CDC Integration

The following architecture represents the planned event-streaming extension.

```mermaid
flowchart TB
    subgraph Application
        UI[React Frontend]
        API[FastAPI Backend]
    end

    subgraph MongoDB
        DB[(MongoDB Atlas)]
        BOOKINGS[Bookings Collection]
        CHANGE[Database Change Stream]
    end

    subgraph Streaming
        CONNECTOR[MongoDB Atlas Source Connector]
        KAFKA[Confluent Cloud]
        TOPIC[cdc.cinebook.bookings]
        CONSUMER[Kafka Consumer]
    end

    UI --> API
    API --> DB
    DB --> BOOKINGS
    BOOKINGS --> CHANGE
    CHANGE --> CONNECTOR
    CONNECTOR --> KAFKA
    KAFKA --> TOPIC
    TOPIC --> CONSUMER
```

### CDC Processing Flow

1. A user creates or changes a booking through the application.
2. FastAPI writes the booking change to MongoDB Atlas.
3. MongoDB Change Streams expose the database change.
4. The Atlas Source Connector publishes change events to Confluent Cloud.
5. Events are written to the booking CDC topic.
6. A Kafka consumer reads and processes the events.

**Note:** The CDC integration is a planned component and will be updated after implementation and testing.

## 7. Architecture Design Considerations

| Design Area | Approach |
|---|---|
| Frontend communication | REST APIs |
| Backend framework | FastAPI |
| Database | MongoDB Atlas |
| Database access | PyMongo Async |
| Seat availability | Embedded seat documents |
| Booking consistency | MongoDB transactions and conditional updates |
| Analytics | MongoDB aggregation pipelines |
| Event streaming | Kafka CDC – planned |

## 8. Conclusion

CineBook uses a modular full-stack architecture to implement movie discovery, show management, seat reservation, and analytics.

The planned Kafka CDC integration will extend the application with event-driven data processing and provide a foundation for real-time downstream consumers.