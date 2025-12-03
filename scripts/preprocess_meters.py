#!/usr/bin/env python3
"""
One-off ETL to convert data/parking_meters.geojson into a lean, preprocessed file
with weekly free bitmasks for fast API queries.

Output: data/parking_meters_preprocessed.parquet (if pyarrow installed)
"""
from pathlib import Path
import sys

import geopandas as gpd

# Reuse logic by importing from backend
REPO_ROOT = Path(__file__).resolve().parents[1]
BACKEND_PATH = REPO_ROOT / "backend"
sys.path.append(str(BACKEND_PATH))

from app.services.load import load_geodata  # noqa: E402


def main():
    src = REPO_ROOT / "data" / "parking_meters.geojson"
    if not src.exists():
        print(f"Source file not found: {src}")
        sys.exit(1)

    gdf = load_geodata(src)

    # Try to write Parquet
    out = REPO_ROOT / "data" / "parking_meters_preprocessed.parquet"
    try:
        gdf.drop(columns=["geometry"]).to_parquet(out)
        # Save geometry separately as WKT to keep it simple
        geom_out = REPO_ROOT / "data" / "parking_meters_geom.wkt"
        gdf.geometry.to_wkt().to_csv(geom_out, index=False)
        print(f"Wrote: {out} and {geom_out}")
    except Exception as e:
        # If pyarrow/fastparquet missing, fall back to GeoJSON
        out_geojson = REPO_ROOT / "data" / "parking_meters_preprocessed.geojson"
        try:
            gdf.to_file(out_geojson, driver="GeoJSON")
            print(f"Wrote GeoJSON fallback: {out_geojson}")
        except Exception as eg:
            print(f"Failed to write outputs: {e}; fallback failed: {eg}")
            sys.exit(2)


if __name__ == "__main__":
    main()
