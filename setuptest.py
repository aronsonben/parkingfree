import geopandas as gpd
import folium

print("GeoPandas version:", gpd.__version__)

# Test folium map
m = folium.Map(location=[42.3601, -71.0589], zoom_start=12)
m.save("test_map.html")
print("✅ Folium test map created: test_map.html")
