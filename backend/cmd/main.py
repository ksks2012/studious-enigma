from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import networkx as nx
import httpx
import polyline

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    # TODO: Adjust allowed origins as needed    
    allow_origins=["http://localhost:5173"],  # Vue dev server
    allow_credentials=True,
    allow_methods=["GET", "POST"],  # Allow all methods (POST, OPTIONS, etc.)
    allow_headers=["*"],  # Allow all headers
)

# Input model
class RouteRequest(BaseModel):
    start: list[float]  # [lat, lon]
    end: list[float]    # [lat, lon]

# Example static shade data (should be processed from OSM in practice)
# Format: { (node1, node2): shade_score }
shade_data = {
    ("A", "B"): 0.8,  # Park segment
    ("B", "C"): 0.2,  # No trees
    ("C", "D"): 0.6   # With trees
}

@app.post("/route")
async def get_shade_route(request: RouteRequest):
    # Call OSRM for route candidates
    async with httpx.AsyncClient() as client:
        osrm_url = f"http://router.project-osrm.org/route/v1/foot/{request.start[1]},{request.start[0]};{request.end[1]},{request.end[0]}?alternatives=2&geometries=polyline"
        response = await client.get(osrm_url)
        routes = response.json().get("routes", [])

    # Build graph and calculate shade scores
    G = nx.Graph()
    best_route = None
    best_shade_score = -1
    best_coordinates = []

    for route in routes:
        # Decode polyline to coordinates
        coords = polyline.decode(route["geometry"])  # List of (lat, lon)
        total_shade = 0
        # Simplified: Assign shade scores to segments (replace with real data)
        for i in range(len(coords) - 1):
            node1, node2 = f"node_{i}", f"node_{i+1}"
            shade = shade_data.get((node1, node2), 0.2)  # Default shade
            G.add_edge(node1, node2, weight=1 - shade)
            total_shade += shade

        # Find path with max shade
        try:
            path = nx.dijkstra_path(G, "node_0", f"node_{len(coords)-1}", weight="weight")
            shade_score = sum(1 - G[path[i]][path[i+1]]["weight"] for i in range(len(path)-1))
            if shade_score > best_shade_score:
                best_shade_score = shade_score
                best_route = path
                best_coordinates = coords  # Use full coordinate list
        except:
            continue

    if best_route:
        return {
            "path": best_coordinates,  # Return lat/lon list for Leaflet
            "shade_score": best_shade_score
        }
    return {"error": "No path found"}