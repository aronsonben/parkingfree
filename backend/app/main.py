from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from .api import router as api_router
from .services.load import load_geodata

app = FastAPI(title="ParkingFree API", version="0.1.0")

# CORS: allow local dev frontends; tighten in prod
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite default
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount routers
app.include_router(api_router, prefix="/api")


@app.get("/health")
def health():
    return {"ok": True}


@app.on_event("startup")
def startup_event():
    """Load geodata and precompute structures in memory."""
    try:
        # Determine repo root from this file (backend/app/main.py -> repo is 2 levels up)
        repo_root = Path(__file__).resolve().parents[2]
        data_path = repo_root / "data" / "parking_meters.geojson"
        if not data_path.exists():
            # Fallback: relative path when running from repo root
            alt = Path.cwd() / "data" / "parking_meters.geojson"
            if alt.exists():
                data_path = alt
            else:
                raise FileNotFoundError(f"Could not find data file at {data_path} or {alt}")

        print(f"Loading data from {data_path}")
        gdf = load_geodata(data_path)
        print(f"Loaded {len(gdf)} parking meters successfully")
        
        # Stash into app state
        app.state.gdf = gdf
    except Exception as e:
        print(f"Error loading geodata: {e}")
        raise

