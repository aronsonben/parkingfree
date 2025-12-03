from __future__ import annotations

from pathlib import Path
import geopandas as gpd

from .schedule import build_weekly_bitmask


def load_geodata(data_path: Path) -> gpd.GeoDataFrame:
    """Load GeoJSON, ensure EPSG:4326, precompute lon/lat and weekly bitmask."""
    gdf = gpd.read_file(str(data_path))
    if gdf.crs is None or gdf.crs.to_epsg() != 4326:
        try:
            gdf = gdf.to_crs(epsg=4326)
        except Exception:
            # If CRS unknown, assume it's already lon/lat
            gdf.set_crs(epsg=4326, inplace=True, allow_override=True)

    # Precompute coordinate columns and filter out invalid geometries
    gdf["lon"] = gdf.geometry.x
    gdf["lat"] = gdf.geometry.y
    
    # Remove rows with invalid coordinates
    valid_coords = gdf["lon"].notna() & gdf["lat"].notna() & \
                  gdf["lon"].between(-180, 180) & gdf["lat"].between(-90, 90)
    gdf = gdf[valid_coords].copy()

    # Build weekly mask for each row
    gdf["_weekly_free_mask"] = gdf["PARK_NO_PAY"].apply(build_weekly_bitmask)

    # Keep lean set of columns for API
    keep_cols = [
        "METER_ID",
        "PARK_NO_PAY",
        "PAY_POLICY",
        "lon",
        "lat",
        "geometry",
        "_weekly_free_mask",
    ]
    existing = [c for c in keep_cols if c in gdf.columns]
    gdf = gdf[existing]

    return gdf
