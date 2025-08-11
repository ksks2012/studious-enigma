from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import networkx as nx
import httpx
import polyline
import json

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],  # Allow all methods (POST, OPTIONS, etc.)
    allow_headers=["*"],
)

with open("../var/shade_scores.json", "r") as f:
    shade_data = json.load(f)

# Input model
class RouteRequest(BaseModel):
    start: list[float]  # [lat, lon]
    end: list[float]    # [lat, lon]

@app.post("/route")
async def get_shade_route(request: RouteRequest):
    # Call OSRM with annotations to get way IDs
    async with httpx.AsyncClient() as client:
        osrm_url = f"http://router.project-osrm.org/route/v1/foot/{request.start[1]},{request.start[0]};{request.end[1]},{request.end[0]}?alternatives=2&geometries=polyline&annotations=true"
        response = await client.get(osrm_url)
        routes = response.json().get("routes", [])

    # Build graph and calculate shade scores
    G = nx.Graph()
    best_route = None
    best_shade_score = -1
    best_coordinates = []

    for route in routes:
        coords = polyline.decode(route["geometry"])
        way_ids = route["legs"][0]["annotation"]["nodes"]  # OSRM's way ID
        total_shade = 0
        for i in range(len(coords) - 1):
            node1, node2 = f"node_{i}", f"node_{i+1}"
            # Use OSM way ID to look up shade score
            way_id = str(way_ids[i]) if i < len(way_ids) else f"road_{i}"
            shade = shade_data.get(way_id, 0.2)  # default 0.2
            G.add_edge(node1, node2, weight=1 - shade)
            total_shade += shade

        try:
            path = nx.dijkstra_path(G, "node_0", f"node_{len(coords)-1}", weight="weight")
            shade_score = sum(1 - G[path[i]][path[i+1]]["weight"] for i in range(len(path)-1))
            if shade_score > best_shade_score:
                best_shade_score = shade_score
                best_route = path
                best_coordinates = coords
        except:
            continue

    if best_route:
        return {
            "path": best_coordinates,
            "shade_score": best_shade_score
        }
    return {"error": "No path found"}
