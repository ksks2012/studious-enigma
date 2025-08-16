import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import polyline
import json
import geopandas as gpd
from shapely.geometry import Point, LineString
from shapely.ops import nearest_points
import time

# Setup logger
logger = logging.getLogger("shade_route")
logging.basicConfig(level=logging.INFO)

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],  # Allow all methods (POST, OPTIONS, etc.)
    allow_headers=["*"],
)

DEFAULT_SHADOW_VALUE = 0.2  # Default shade value for roads not found in shade data

# Load shade scores and road geometries
try:
    with open("../var/shade_scores.json", "r") as f:
        shade_data = json.load(f)
    # Load road geometries for spatial matching
    roads_gdf = gpd.read_file("../var/taipei_roads.geojson")
    roads_gdf = roads_gdf.to_crs(epsg=4326)  # Ensure WGS84
    # Convert to a projected CRS for accurate distance calculations (Taiwan TM2 zone 121)
    roads_gdf = roads_gdf.to_crs(epsg=3826)
    # Create a mapping from way_id to shade_score
    roads_gdf['way_id'] = roads_gdf['@id'].str.replace('way/', '')
    roads_gdf['shade_score'] = roads_gdf['way_id'].map(shade_data).fillna(DEFAULT_SHADOW_VALUE)
    logger.info(f"Loaded {len(roads_gdf)} roads with shade data")
except FileNotFoundError as e:
    shade_data = {}
    roads_gdf = None
    logger.warning(f"Data files not found: {e}, using default shade values")

# Input model
class RouteRequest(BaseModel):
    start: list[float] | str  # [lat, lon] or place name
    end: list[float] | str    # [lat, lon] or place name

async def geocode_location(location):
    """
    Convert place name to coordinates using predefined locations or Nominatim geocoding
    """
    if isinstance(location, list) and len(location) == 2:
        # Already coordinates
        return location
    
    if isinstance(location, str):
        # Predefined locations for common places in Taipei
        predefined_locations = {
            "台北車站": [25.0477, 121.5171],
            "台北101": [25.0337, 121.5645],
            "西門町": [25.0418, 121.5063],
            "信義區": [25.0330, 121.5696],
            "中正區": [25.0330, 121.5190],
            "大安區": [25.0267, 121.5436],
            "taipei main station": [25.0477, 121.5171],
            "taipei 101": [25.0337, 121.5645],
            "ximending": [25.0418, 121.5063],
            "xinyi district": [25.0330, 121.5696],
            "zhongzheng district": [25.0330, 121.5190],
            "da'an district": [25.0267, 121.5436],
        }
        
        # Check predefined locations first
        location_lower = location.lower().strip()
        if location_lower in predefined_locations:
            coords = predefined_locations[location_lower]
            logger.info(f"Found predefined location '{location}' at {coords}")
            return coords
        
        # Try Nominatim for other locations
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                nominatim_url = "https://nominatim.openstreetmap.org/search"
                params = {
                    "q": f"{location}, Taipei, Taiwan",
                    "format": "json",
                    "limit": 1,
                    "bounded": 1,
                    "viewbox": "121.3,25.3,121.8,24.8",  # Taipei bounding box
                    "accept-language": "zh,en"  # Prefer Chinese, fallback to English
                }
                headers = {
                    "User-Agent": "Shadower-Route-App/1.0"
                }
                
                # Respect Nominatim rate limit (1 req/s)
                time.sleep(1)
                
                response = await client.get(nominatim_url, params=params, headers=headers)
                response.raise_for_status()
                data = response.json()
                
                if not data:
                    logger.warning(f"No results found for '{location}'")
                    raise HTTPException(status_code=404, detail=f"Location '{location}' not found")
                
                lat = float(data[0]["lat"])
                lon = float(data[0]["lon"])
                logger.info(f"Geocoded '{location}' to [{lat}, {lon}]")
                return [lat, lon]
                    
        except Exception as e:
            logger.error(f"Geocoding error for '{location}': {e}")
            raise ValueError(f"Unable to find location '{location}'. Try using coordinates [lat, lon] instead.")
    
    raise ValueError("Invalid location format")

def get_shade_for_coordinates(coords_list, roads_gdf):
    """
    Get shade scores for a list of coordinates by matching to nearest roads
    """
    if roads_gdf is None or len(coords_list) < 2:
        return [DEFAULT_SHADOW_VALUE] * max(1, len(coords_list) - 1)
    
    shade_scores = []
    
    for i in range(len(coords_list) - 1):
        coord1, coord2 = coords_list[i], coords_list[i + 1]
        # Create a line segment for this part of the route
        line_segment = LineString([Point(coord1[1], coord1[0]), Point(coord2[1], coord2[0])])
        
        # Convert line segment to the same CRS as roads
        line_gdf = gpd.GeoDataFrame([1], geometry=[line_segment], crs="EPSG:4326")
        line_gdf = line_gdf.to_crs(roads_gdf.crs)
        line_segment_projected = line_gdf.geometry.iloc[0]
        
        # Find the nearest road
        distances = roads_gdf.geometry.distance(line_segment_projected)
        nearest_idx = distances.idxmin()
        nearest_distance = distances.iloc[nearest_idx]
        
        # Use the shade score if the road is close enough (within 50m)
        if nearest_distance < 50:  # 50 meters
            shade_score = roads_gdf.iloc[nearest_idx]['shade_score']
        else:
            shade_score = DEFAULT_SHADOW_VALUE
            
        shade_scores.append(shade_score)
        logger.debug(f"Segment {i}: distance={nearest_distance:.1f}m, shade={shade_score:.3f}")
    
    return shade_scores

@app.post("/route")
async def get_shade_route(request: RouteRequest):
    # Convert locations to coordinates if needed
    try:
        start_coords = await geocode_location(request.start)
        end_coords = await geocode_location(request.end)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    # Validate coordinates
    if not (-90 <= start_coords[0] <= 90 and -180 <= start_coords[1] <= 180 and
            -90 <= end_coords[0] <= 90 and -180 <= end_coords[1] <= 180):
        raise HTTPException(status_code=400, detail="Invalid coordinates")

    logger.info(f"Route from {start_coords} to {end_coords}")

    # Call OSRM
    async with httpx.AsyncClient() as client:
        osrm_url = f"http://router.project-osrm.org/route/v1/foot/{start_coords[1]},{start_coords[0]};{end_coords[1]},{end_coords[0]}?alternatives=3&geometries=polyline&annotations=true&overview=full"
        try:
            response = await client.get(osrm_url)
            response.raise_for_status()
            data = response.json()
            if data.get("code") != "Ok":
                raise HTTPException(status_code=400, detail=f"OSRM error: {data.get('message', 'Unknown error')}")
            routes = data.get("routes", [])
        except httpx.HTTPError as e:
            raise HTTPException(status_code=503, detail=f"OSRM request failed: {str(e)}")

    if not routes:
        raise HTTPException(status_code=404, detail="No routes found by OSRM")

    logger.info(f"OSRM returned {len(routes)} routes")
    logger.info(f"shade_data keys: {list(shade_data.keys())[:10]}")

    # Initialize results
    shade_result = {"path": [], "shade_score": 0, "distance": 0}
    shortest_result = {"path": [], "shade_score": 0, "distance": 0}

    # Process shortest route
    shortest_coords = polyline.decode(routes[0]["geometry"])
    shortest_distance = routes[0]["distance"] / 1000
    
    # Get shade scores using geographic matching
    shade_scores = get_shade_for_coordinates(shortest_coords, roads_gdf)
    total_shade = sum(shade_scores)
    total_segments = len(shade_scores)
    
    logger.info(f"Shortest route: {total_segments} segments, total_shade={total_shade:.2f}")
    
    shortest_result = {
        "path": shortest_coords,
        "shade_score": total_shade / max(1, total_segments) if total_segments > 0 else DEFAULT_SHADOW_VALUE,
        "distance": shortest_distance
    }

    # Process shade-optimized route - find best route among alternatives
    best_shade_score = -1
    best_coordinates = []
    best_distance = 0
    
    for route_idx, route in enumerate(routes):
        coords = polyline.decode(route["geometry"])
        distance = route["distance"] / 1000
        
        # Get shade scores using geographic matching
        shade_scores = get_shade_for_coordinates(coords, roads_gdf)
        total_shade = sum(shade_scores)
        total_segments = len(shade_scores)
        
        # Calculate average shade score for this route
        route_shade_score = total_shade / max(1, total_segments) if total_segments > 0 else DEFAULT_SHADOW_VALUE
        
        logger.info(f"Route {route_idx}: {total_segments} segments, avg_shade={route_shade_score:.3f}")
        
        # Select route with highest shade score
        if route_shade_score > best_shade_score:
            best_shade_score = route_shade_score
            best_coordinates = coords
            best_distance = distance
            logger.info(f"New best route {route_idx} with shade score: {route_shade_score:.3f}")

    if best_coordinates:
        shade_result = {
            "path": best_coordinates,
            "shade_score": best_shade_score,
            "distance": best_distance
        }
    else:
        logger.warning("No shade-optimized route found, using shortest route")
        shade_result = shortest_result

    return {
        "shade_route": shade_result,
        "shortest_route": shortest_result
    }