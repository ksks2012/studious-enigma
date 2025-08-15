#!/usr/bin/env python3
import json
import geopandas as gpd
import polyline

# Replicate the loading logic from main.py
DEFAULT_SHADOW_VALUE = 0.2

def get_shade_for_coordinates(coords_list, roads_gdf):
    """Test version of the geographic matching function"""
    if roads_gdf is None or len(coords_list) < 2:
        return [DEFAULT_SHADOW_VALUE] * max(1, len(coords_list) - 1)
    
    from shapely.geometry import Point, LineString
    
    shade_scores = []
    for i in range(len(coords_list) - 1):
        coord1, coord2 = coords_list[i], coords_list[i + 1]
        # Create a line segment for this part of the route
        line_segment = LineString([Point(coord1[1], coord1[0]), Point(coord2[1], coord2[0])])
        
        # Find the nearest road
        distances = roads_gdf.geometry.distance(line_segment)
        nearest_idx = distances.idxmin()
        nearest_distance = distances.iloc[nearest_idx]
        
        # Use the shade score if the road is close enough (within ~50m)
        if nearest_distance < 0.0005:  # roughly 50m in degrees
            shade_score = roads_gdf.iloc[nearest_idx]['shade_score']
        else:
            shade_score = DEFAULT_SHADOW_VALUE
            
        shade_scores.append(shade_score)
        print(f"Segment {i}: distance={nearest_distance:.6f}, shade={shade_score:.3f}")
    
    return shade_scores

try:
    # Load data
    with open("./var/shade_scores.json", "r") as f:
        shade_data = json.load(f)
    
    roads_gdf = gpd.read_file("./var/taipei_roads.geojson")
    roads_gdf = roads_gdf.to_crs(epsg=4326)
    roads_gdf['way_id'] = roads_gdf['@id'].str.replace('way/', '')
    roads_gdf['shade_score'] = roads_gdf['way_id'].map(shade_data).fillna(DEFAULT_SHADOW_VALUE)
    
    print(f"Loaded {len(roads_gdf)} roads with shade data")
    print(f"Sample shade scores: {roads_gdf['shade_score'].describe()}")
    
    # Test coordinates (small segment in Taipei)
    test_coords = [
        [25.0330, 121.5654],
        [25.0335, 121.5660],
        [25.0340, 121.5665]
    ]
    
    print(f"\nTesting geographic matching with {len(test_coords)} coordinates")
    shade_scores = get_shade_for_coordinates(test_coords, roads_gdf)
    print(f"Final shade scores: {shade_scores}")
    if shade_scores:
        print(f"Average shade: {sum(shade_scores) / len(shade_scores):.3f}")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
