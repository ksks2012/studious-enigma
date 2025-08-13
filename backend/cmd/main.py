import logging
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import networkx as nx
import httpx
import polyline
import json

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

# Load shade scores
try:
    with open("../var/shade_scores.json", "r") as f:
        shade_data = json.load(f)
except FileNotFoundError:
    shade_data = {}
    logger.warning("shade_scores.json not found, using default shade values")

# Input model
class RouteRequest(BaseModel):
    start: list[float]  # [lat, lon]
    end: list[float]    # [lat, lon]

@app.post("/route")
async def get_shade_route(request: RouteRequest):
    # Validate input coordinates
    if not (-90 <= request.start[0] <= 90 and -180 <= request.start[1] <= 180 and
            -90 <= request.end[0] <= 90 and -180 <= request.end[1] <= 180):
        raise HTTPException(status_code=400, detail="Invalid coordinates")

    # Call OSRM
    async with httpx.AsyncClient() as client:
        osrm_url = f"http://router.project-osrm.org/route/v1/foot/{request.start[1]},{request.start[0]};{request.end[1]},{request.end[0]}?alternatives=3&geometries=polyline&annotations=true&overview=full"
        try:
            response = await client.get(osrm_url)
            response.raise_for_status()
            routes = response.json().get("routes", [])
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
    shortest_way_ids = routes[0]["legs"][0]["annotation"].get("ways", [])
    shortest_shade = 0
    for i in range(len(shortest_coords) - 1):
        way_id = str(shortest_way_ids[i]) if i < len(shortest_way_ids) else f"road_{i}"
        shade = shade_data.get(way_id, 0.5 if "park" in way_id.lower() else 0.2)
        shortest_shade += shade
        logger.info(f"Shortest route way_id: {way_id}, shade: {shade}")
    shortest_result = {
        "path": shortest_coords,
        "shade_score": shortest_shade / max(1, len(shortest_coords) - 1),
        "distance": shortest_distance
    }

    # Process shade-optimized route
    G = nx.Graph()
    best_shade_score = -1
    best_coordinates = []
    best_distance = 0
    for route_idx, route in enumerate(routes):
        coords = polyline.decode(route["geometry"])
        distance = route["distance"] / 1000
        way_ids = route["legs"][0]["annotation"].get("ways", [])
        total_shade = 0
        for i in range(len(coords) - 1):
            node1, node2 = f"node_{i}", f"node_{i+1}"
            way_id = str(way_ids[i]) if i < len(way_ids) else f"road_{i}"
            shade = shade_data.get(way_id, 0.5 if "park" in way_id.lower() else 0.2)
            G.add_edge(node1, node2, weight=1 - shade)
            total_shade += shade
            logger.info(f"Route {route_idx} way_id: {way_id}, shade: {shade}")

        try:
            path = nx.dijkstra_path(G, "node_0", f"node_{len(coords)-1}", weight="weight")
            shade_score = sum(1 - G[path[i]][path[i+1]]["weight"] for i in range(len(path)-1))
            if shade_score > best_shade_score:
                best_shade_score = shade_score
                best_coordinates = coords
                best_distance = distance
        except nx.NetworkXNoPath:
            logger.error(f"No path found for route {route_idx}")
            continue

    if best_coordinates:
        shade_result = {
            "path": best_coordinates,
            "shade_score": best_shade_score / max(1, len(best_coordinates) - 1),
            "distance": best_distance
        }
    else:
        logger.warning("No shade-optimized route found, using shortest route")
        shade_result = shortest_result

    return {
        "shade_route": shade_result,
        "shortest_route": shortest_result
    }