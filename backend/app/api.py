from fastapi import APIRouter, Query, HTTPException
from typing import Optional

from .utils.tz import parse_to_local
from .services.filter import filter_meters

router = APIRouter()


@router.get("/meters")
def get_meters(
    datetime: str = Query(..., description="ISO datetime, e.g., 2025-10-21T17:30:00-04:00"),
    bbox: str = Query(..., description="minLon,minLat,maxLon,maxLat"),
    limit: int = Query(5000, ge=1, le=50000),
):
    """Return meters that are free at the given datetime within the bbox as GeoJSON."""
    # Parse datetime to America/New_York
    try:
        dt_local = parse_to_local(datetime)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid datetime: {e}")

    # Parse bbox
    try:
        parts = [float(x) for x in bbox.split(",")]
        if len(parts) != 4:
            raise ValueError("bbox must have 4 comma-separated numbers")
        minx, miny, maxx, maxy = parts
        if minx >= maxx or miny >= maxy:
            raise ValueError("bbox coordinates invalid: min must be < max")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid bbox: {e}")

    from .main import app  # lazy import to access state
    if not hasattr(app.state, "gdf"):
        raise HTTPException(status_code=503, detail="Data not loaded yet")

    gdf = app.state.gdf
    fc = filter_meters(gdf, dt_local, (minx, miny, maxx, maxy), limit=limit)
    return fc
