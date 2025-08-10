from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import networkx as nx
import httpx
import json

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
    # Call OSRM to get route candidates
    async with httpx.AsyncClient() as client:
        osrm_url = f"http://router.project-osrm.org/route/v1/foot/{request.start[1]},{request.start[0]};{request.end[1]},{request.end[0]}?alternatives=2"
        response = await client.get(osrm_url)
        routes = response.json().get("routes", [])

    # Build graph
    G = nx.Graph()
    for route in routes:
        # Simplified: assume route is a sequence of nodes
        nodes = route["legs"][0]["steps"]  # Actually need to parse OSRM geometry
        for i in range(len(nodes)-1):
            node1, node2 = f"node_{i}", f"node_{i+1}"
            # Lookup shade score, default 0.2
            shade = shade_data.get((node1, node2), 0.2)
            G.add_edge(node1, node2, weight=1 - shade)  # Low shade = high cost

    # Find optimal path
    try:
        path = nx.dijkstra_path(G, "node_0", f"node_{len(nodes)-1}", weight="weight")
        return {"path": path, "shade_score": sum(1 - G[path[i]][path[i+1]]["weight"] for i in range(len(path)-1))}
    except:
        return {"error": "No path found"}