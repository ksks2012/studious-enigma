import geopandas as gpd
import json

# Load data
try:
    trees = gpd.read_file("./var/taipei_trees.geojson")
    roads = gpd.read_file("./var/taipei_roads.geojson")
except FileNotFoundError as e:
    print(f"Error: {e}. Please ensure taipei_trees.geojson and taipei_roads.geojson exist.")
    exit(1)

# Ensure CRS is WGS84 (EPSG:4326)
trees = trees.to_crs(epsg=4326)
roads = roads.to_crs(epsg=4326)

# Filter pedestrian-friendly roads
valid_highways = ["pedestrian", "footway", "residential", "secondary", "tertiary"]
roads = roads[roads["highway"].isin(valid_highways)]

# Create 30m buffer for trees
trees_buffer = trees.buffer(30 / 111000)  # 30m buffer

# Calculate shade scores
shade_scores = {}
for idx, road in roads.iterrows():
    way_id = str(road.get("id", f"road_{idx}")).replace("way/", "")  # Remove way/ prefix
    intersection = trees_buffer.intersection(road.geometry)
    shade = intersection.length.sum() / road.geometry.length if road.geometry.length > 0 else 0.2
    # Higher default for pedestrian/footway or park-related roads
    base_shade = 0.6 if road.get("highway") in ["pedestrian", "footway"] or "park" in (road.get("name") or "").lower() else 0.3
    shade_scores[way_id] = min(max(shade, base_shade), 1.0)
    print(f"Road {way_id}: shade={shade_scores[way_id]}")

# Save to JSON
with open("shade_scores.json", "w") as f:
    json.dump(shade_scores, f)

print(f"Generated {len(shade_scores)} shade scores")