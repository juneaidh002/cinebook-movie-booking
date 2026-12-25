# CineBook frontend (React + Vite)

## Requirements
- Node.js 20.19+ or 22.12+
- Your CineBook FastAPI backend running at `http://127.0.0.1:8000`

## Run

```bash
npm install
cp .env.example .env
npm run dev
```

On Windows PowerShell, copy the environment file with:

```powershell
Copy-Item .env.example .env
```

Open the URL printed by Vite, usually `http://localhost:5173`.

If the backend runs on a different address, update `VITE_API_BASE_URL` in `.env` and restart Vite.

## Backend CORS setup

If the browser reports a CORS error, add this to `backend/app/main.py` after creating `app = FastAPI(...)`:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Restart FastAPI after changing the backend.

## API endpoints used
- `GET /movies/`
- `GET /movies/{movie_id}/shows?city=...`
- `GET /shows/{show_id}/seats`
- `POST /bookings`

The UI expects the API response fields established in the CineBook backend: movie `id`, show `id`, seat `seat/category/status`, show `prices`, and booking `booking_id`.
