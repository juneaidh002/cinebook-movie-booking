# CineBook – Frontend Documentation

## 1. Overview

CineBook frontend is developed using React and Vite. It provides a movie-booking interface that communicates with the FastAPI backend through REST APIs.

## 2. Technology Stack

- React
- Vite
- JavaScript
- CSS
- Fetch API

## 3. Key Features

- Browse available movies.
- Select a city and movie.
- View available show timings.
- Check seat availability.
- Select seats and calculate ticket prices.
- Confirm bookings and display booking details.

## 4. Application Flow

```text
Movie Listing
     |
     v
Movie Selection
     |
     v
City and Show Selection
     |
     v
Seat Selection
     |
     v
Booking Confirmation
```

## 5. Backend Integration

The frontend communicates with FastAPI using HTTP requests.

Backend base URL:

`http://127.0.0.1:8000`

The API URL is configured using the `VITE_API_BASE_URL` environment variable.

## 6. Running the Frontend

```bash
cd cinebook-frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

The FastAPI backend must also be running for API-driven features.

## 7. Conclusion

The React frontend provides the user interface for CineBook and integrates with the FastAPI backend for movie discovery, show selection, seat availability and booking operations.