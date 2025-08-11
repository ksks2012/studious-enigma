import geopandas as gpd
import json

def generate_shade_scores():
    # Read data (assuming GeoJSONs are already downloaded)
    trees = gpd.read_file("./var/taipei_trees.geojson")
    roads = gpd.read_file("./var/taipei_roads.geojson")

    # Ensure coordinate systems are consistent (WGS84: EPSG:4326)
    trees = trees.to_crs(epsg=4326)
    roads = roads.to_crs(epsg=4326)

    # Create a 10-meter buffer around trees (simulate shade area)
    trees_buffer = trees.buffer(10 / 111000)  # 10m to degrees (approx. 1 degree = 111km)

    # Calculate shade score for each road
    shade_scores = {}
    for idx, road in roads.iterrows():
        road_id = road.get("id", f"road_{idx}")  # OSM way ID or custom
        # Calculate intersection between road and tree shade buffer
        intersection = trees_buffer.intersection(road.geometry)
        # Shade score = intersection length / road length (range 0 to 1)
        shade = intersection.length.sum() / road.geometry.length if road.geometry.length > 0 else 0.2
        shade_scores[road_id] = min(max(shade, 0.2), 1.0)  # Clamp to [0.2, 1.0]

    # Save as JSON for backend use
    with open("shade_scores.json", "w") as f:
        json.dump(shade_scores, f)

    print("Shade scores generated:", shade_scores)

if __name__ == "__main__":
    generate_shade_scores()