from __future__ import annotations

import datetime as dt
from typing import Iterable, Tuple, Dict, Any
import math

import pandas as pd

from .schedule import is_free_at

Bbox = Tuple[float, float, float, float]


def _filter_bbox(df: "pd.DataFrame", bbox: Bbox) -> "pd.DataFrame":
    minx, miny, maxx, maxy = bbox
    return df[(df["lon"] >= minx) & (df["lon"] <= maxx) & (df["lat"] >= miny) & (df["lat"] <= maxy)]


def _clean_value(val):
    """Clean pandas/numpy values for JSON serialization."""
    if pd.isna(val) or (isinstance(val, float) and (math.isnan(val) or math.isinf(val))):
        return None
    return val


def _as_feature(row: "pd.Series") -> Dict[str, Any]:
    # Clean coordinates - skip features with invalid coordinates
    lon = _clean_value(row["lon"])
    lat = _clean_value(row["lat"])
    
    if lon is None or lat is None:
        return None  # Will be filtered out
    
    return {
        "type": "Feature",
        "geometry": {"type": "Point", "coordinates": [lon, lat]},
        "properties": {
            "id": _clean_value(row.get("METER_ID")),
            "PARK_NO_PAY": _clean_value(row.get("PARK_NO_PAY")),
            "PAY_POLICY": _clean_value(row.get("PAY_POLICY")),
        },
    }


def filter_meters(gdf, dt_local: dt.datetime, bbox: Bbox, limit: int = 5000) -> Dict[str, Any]:
    subset = _filter_bbox(gdf, bbox)

    # Time filter via precomputed mask
    if "_weekly_free_mask" not in subset.columns:
        # Defensive: if mask missing, return empty
        filtered = subset.iloc[0:0]
    else:
        mask = subset["_weekly_free_mask"].apply(lambda m: is_free_at(m, dt_local))
        filtered = subset[mask]

    if limit is not None and len(filtered) > limit:
        filtered = filtered.head(limit)

    features = [_as_feature(row) for _, row in filtered.iterrows()]
    # Filter out None features (invalid coordinates)
    features = [f for f in features if f is not None]
    return {"type": "FeatureCollection", "features": features}
