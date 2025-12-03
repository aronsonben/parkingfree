# ParkingFree (prototype)

End-to-end scaffold to serve Boston parking meters via FastAPI and visualize free meters by date/time with React + Mapbox GL.

## Structure

- backend/ — FastAPI app loading GeoJSON, computing weekly free bitmasks, and serving a filtered GeoJSON endpoint
- frontend/ — Vite React + Mapbox GL JS app with date-time input and viewport-driven fetching
- scripts/ — one-off ETL helpers (optional)
- data/ — source `parking_meters.geojson` already present

## Backend: run locally

Create/activate a Python 3.12 venv (you seem to have one at `env/` already) and install backend deps:

```bash
# macOS zsh
python -m venv .venv    # optional; or use your existing env
source .venv/bin/activate
pip install -r backend/requirements.txt
uvicorn backend.app.main:app --reload --port 8000
```

API:
- GET http://localhost:8000/health
- GET http://localhost:8000/api/meters?datetime=2025-10-21T17:30:00-04:00&bbox=-71.2,42.28,-70.95,42.43

Notes:
- The service loads `data/parking_meters.geojson` on startup and precomputes weekly bitmasks in memory.
- Timezone assumed: America/New_York.

## Frontend: run locally

```bash
cd frontend
cp .env.example .env   # set VITE_MAPBOX_TOKEN
npm install
npm run dev
```

Open http://localhost:5173 and set a date/time; pan/zoom map to fetch free meters for the current viewport.

You can point the frontend to a non-local backend by editing `VITE_API_BASE` in `.env`.

## Preprocess script (optional)

If you want to persist a preprocessed file:

```bash
python scripts/preprocess_meters.py
```

This attempts to write `data/parking_meters_preprocessed.parquet` (requires pyarrow) and a geometry WKT CSV. Backend currently loads the original GeoJSON and computes masks on startup, which is fine for the dataset size.

## Next steps

- Add backend tests for the time-rule parser and endpoint edge cases
- Tighten CORS and add gzip/brotli in production
- Cluster styling tweaks and popups with meter details
- Optional: move to vector tiles if dataset grows
