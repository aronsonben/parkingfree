import geopandas as gpd

# Load the GeoJSON (easiest to start with)
meters = gpd.read_file("parking_meters.geojson")

# Inspect
print(meters.head())
print(meters.columns)

# Check CRS (coordinate system)
print(meters.crs)
