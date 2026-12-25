# CineBook – Movie Ticket Booking Platform

A full-stack movie ticket booking application built using **MongoDB Atlas, FastAPI, Python, and React**. CineBook demonstrates database design, REST API development, atomic seat reservations, aggregation pipelines, and a modern movie-booking interface.

> **Project status:** Core booking application implemented. Kafka Change Data Capture (CDC) integration is planned.

---

## 1. Project Overview

CineBook is a movie ticket booking platform designed to demonstrate an end-to-end application architecture.

Users can browse movies, explore available shows, check seat availability, select seats, and confirm bookings through a web interface.

The backend is developed using FastAPI and communicates with MongoDB Atlas through PyMongo's asynchronous client.

The booking workflow uses MongoDB transactions and conditional updates to prevent multiple users from booking the same seats.

---

## 2. Key Features

### Movie Management
- Browse available movies.
- Filter movies by city, language, and genre.
- Retrieve individual movie information.

### Show Management
- Retrieve shows based on movie, city, and date.
- View seat availability for each show.
- Display available and booked seats.

### Booking Management
- Select multiple seats in a single booking.
- Validate users, shows, and seat availability.
- Calculate booking amounts based on seat categories.
- Use MongoDB transactions for atomic booking operations.
- Prevent duplicate seat reservations.

### Analytics
- Revenue generated per movie.
- Show occupancy percentage.
- Top-performing movies based on ticket sales.
- Peak show timings based on confirmed bookings.

### Frontend
- React-based movie booking interface.
- Movie and show selection.
- Interactive seat selection.
- Booking confirmation.

### Planned Features
- MongoDB Atlas Change Data Capture.
- Kafka event streaming using Confluent Cloud.
- Real-time booking event consumption.

---

## 3. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, FastAPI |
| Database | MongoDB Atlas |
| Database Driver | PyMongo Async |
| API Documentation | Swagger UI / OpenAPI |
| Event Streaming | Apache Kafka (planned) |
| Kafka Platform | Confluent Cloud (planned) |
| Version Control | Git, GitHub |

---

## 4. Application Architecture

### Current Architecture

```text
             User
               |
               v
        React + Vite UI
               |
          REST API Calls
               |
               v
          FastAPI Backend
               |
       +-------+-------+
       |       |       |
       v       v       v
     Movies  Shows  Bookings
       |       |       |
       +-------+-------+
               |
               v
          MongoDB Atlas
               |
       +-------+-------+
       |               |
       v               v
  Aggregations    Booking Data
  and Analytics   and Seat Status
```

### Planned CDC Architecture

```text
       MongoDB Atlas
              |
              v
     Atlas Source Connector
              |
              v
       Confluent Cloud
              |
              v
       Kafka Topic
              |
              v
       Kafka Consumer
```

---

## 5. Project Structure

```text
cinebook-movie-booking/
│
├── backend/
│   ├── app/
│   │   ├── database/
│   │   │   └── connection.py
│   │   ├── models/
│   │   ├── routes/
│   │   ├── services/
│   │   ├── config.py
│   │   └── main.py
│   │
│   ├── scripts/
│   │   ├── seed_data.py
│   │   ├── validation.py
│   │   └── create_indexes.py
│   │
│   ├── .env.example
│   └── requirements.txt
│
├── cinebook-frontend/
│   ├── src/
│   ├── public/
│   ├── index.html
│   └── package.json
│
├── kafka/
│
├── docs/
│
├── .gitignore
└── README.md
```

---

## 6. Database Design

The application uses MongoDB Atlas with the following collections:

| Collection | Purpose |
|---|---|
| `movies` | Movie details, genres, languages, and supported cities |
| `theaters` | Theater and screen information |
| `users` | User information |
| `shows` | Show schedules, pricing, and embedded seat availability |
| `bookings` | Booking details, selected seats, amount, and status |

### Data Modelling Approach

- Movie, theater, and user information are maintained in separate collections.
- Seat availability is embedded inside show documents.
- Booking records reference shows and users through their IDs.
- Booking snapshots preserve relevant movie and theater details.
- Schema validation is applied to important collections.
- Indexes are created to support common query patterns.

---

## 7. Getting Started

### Prerequisites

Install the following:

- Python 3.10 or later.
- Node.js and npm.
- Git.
- MongoDB Atlas account.

### Step 1 – Clone the repository

```bash
git clone https://github.com/juneaidh002/cinebook-movie-booking.git

cd cinebook-movie-booking
```

### Step 2 – Configure the backend

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment:

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using `.env.example` as a reference.

Configure:

```env
MONGODB_URI=your_mongodb_atlas_connection_string
MONGODB_DB=cinebook
```

**Important:** Never commit your actual `.env` file or database credentials.

### Step 3 – Initialize the database

Run the database initialization scripts from the project root or use the paths appropriate to your script setup.

```bash
python scripts/create_database.py
python scripts/seed_data.py
python scripts/validation.py
python scripts/create_indexes.py
```

Ensure your MongoDB Atlas cluster is accessible before running these scripts.

### Step 4 – Start the backend

From the `backend` directory:

```bash
uvicorn app.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### Step 5 – Start the frontend

Open another terminal:

```bash
cd cinebook-frontend
```

Install dependencies:

```bash
npm install
```

Create a `.env` file:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the development server:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

Keep both backend and frontend servers running while using the application.

---

## 8. API Endpoints

The following endpoints are implemented in the backend.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/movies/` | List and filter movies |
| GET | `/movies/{movie_id}` | Retrieve movie details |
| GET | `/movies/{movie_id}/shows` | Retrieve movie shows |
| GET | `/shows/{show_id}/seats` | Check seat availability |
| POST | `/bookings` | Create a booking |
| GET | `/bookings/{booking_id}` | Retrieve booking details |
| GET | `/bookings/user/{user_id}/all` | Retrieve user bookings |
| GET | `/analytics/revenue-per-movie` | Revenue analytics |
| GET | `/analytics/show-occupancy` | Show occupancy analytics |
| GET | `/analytics/top-movies` | Top movie analytics |
| GET | `/analytics/peak-show-slots` | Peak show timing analytics |

Refer to Swagger UI for request schemas and response examples.

---

## 9. Booking Workflow

The booking process follows these steps:

1. Receive the user's booking request.
2. Validate the user and show.
3. Validate the requested seat numbers.
4. Check that all requested seats are available.
5. Calculate the booking amount based on seat categories.
6. Start a MongoDB transaction.
7. Update all requested seats using a conditional update.
8. Insert the booking record.
9. Commit the transaction.

If any requested seat is unavailable, the booking operation fails without partially reserving the remaining seats.

---

## 10. Future Enhancements

- Integrate MongoDB Atlas Source Connector with Confluent Cloud.
- Stream booking changes into Kafka topics.
- Develop Kafka consumers for processing booking events.
- Implement real-time booking analytics.
- Add seat-hold expiration using TTL-based mechanisms.
- Improve frontend responsiveness and user experience.

---

## 11. Learning Outcomes

This project demonstrates practical implementation of:

- MongoDB data modelling and schema validation.
- MongoDB indexing and aggregation pipelines.
- FastAPI REST API development.
- Asynchronous database operations using PyMongo.
- Transaction-based booking and concurrency control.
- React frontend integration with REST APIs.
- Git and GitHub version control.
- Event-driven architecture (planned Kafka integration).

---

## 12. Author

**Shaik Juneaidh Mohammad**

GitHub: [@juneaidh002](https://github.com/juneaidh002)

Project Repository: [cinebook-movie-booking](https://github.com/juneaidh002/cinebook-movie-booking)

---

*Built as an end-to-end learning project to explore modern backend development, NoSQL databases, full-stack integration, and event-driven systems.*
