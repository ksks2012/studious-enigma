# Shade-Optimized Route Planner MVP

## Overview
This is a Minimum Viable Product (MVP) for a web application that finds the shadiest walking route in Taipei City, prioritizing paths with tree cover or park areas to minimize sun exposure. The application uses **FastAPI** for the backend, **Vue.js** with **Leaflet.js** for the frontend, and integrates **OpenStreetMap (OSM)** and **OSRM** for map data and route calculation.

The MVP focuses on:
- Allowing users to input start and end points (currently hardcoded coordinates).
- Calculating a route with the highest "shade score" based on static shade data.
- Displaying the route on an interactive map with a shade score percentage.

## Features
- **Route Calculation**: Computes the shadiest walking route between two points in Taipei City using a modified Dijkstra’s algorithm.
- **Shade Scoring**: Assigns shade scores to road segments (mock data for now, to be replaced with real OSM tree/park data).
- **Interactive Map**: Displays the route on a Leaflet map with OpenStreetMap tiles.
- **CORS Support**: Handles cross-origin requests between the Vue frontend (`localhost:5173`) and FastAPI backend (`localhost:8000`).
- **API Integration**: Uses OSRM for route candidates and polyline decoding for accurate path rendering.

## Current Limitations
- **Static Shade Data**: Uses mock shade scores (`shade_data` dictionary) instead of real tree/park data from Taipei’s open datasets.
- **Hardcoded Coordinates**: Start and end points are hardcoded (e.g., Taipei 101 to Taipei Main Station). Address-to-coordinate conversion is not yet implemented.
- **Simplified Routing**: Routes are calculated based on mock data and may not fully reflect Taipei’s complex road network.
- **No Time/Weather**: Does not account for time-based sun position or weather conditions (planned for phase 2).

## Tech Stack
- **Backend**: Python 3.12+, FastAPI, NetworkX, httpx, polyline
- **Frontend**: Vue 3, Leaflet.js, Axios, Vite
- **Data Sources**: OpenStreetMap (OSM) via Overpass API, OSRM for routing
- **Deployment**: Local development (planned for Vercel/Heroku)

## Setup Instructions

### Prerequisites
- **Python**: 3.12 or higher
- **Node.js**: 16 or higher
- **npm**: For Vue dependencies
- **Git**: For cloning the repository

### Backend Setup
1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd <repository-folder>/backend
   ```
2. Install dependencies:
   ```bash
   pip install fastapi uvicorn networkx httpx polyline
   ```
3. Run the FastAPI server:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```
   The backend will be available at `http://localhost:8000`.

### Frontend Setup
1. Navigate to the frontend directory:
   ```bash
   cd <repository-folder>/frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the Vue development server:
   ```bash
   npm run dev
   ```
   The frontend will be available at `http://localhost:5173`.

### Testing
1. Open `http://localhost:5173` in a browser.
2. Enter start and end points (currently hardcoded as Taipei 101 `[25.033, 121.565]` to Taipei Main Station `[25.047, 121.517]`).
3. Click "Calculate Route" to display the shadiest route on the map with its shade score.

### Example API Call
Test the `/route` endpoint using `curl`:
```bash
curl -X POST http://localhost:8000/route -H "Content-Type: application/json" -d '{"start": [25.033, 121.565], "end": [25.047, 121.517]}'
```
Expected response:
```json
{
  "path": [[25.033, 121.565], [25.035, 121.566], ..., [25.047, 121.517]],
  "shade_score": 0.85
}
```

## Project Structure
- **backend/main.py**: FastAPI application with `/route` endpoint, handling OSRM requests and shade-optimized routing.
- **frontend/src/App.vue**: Vue component with Leaflet map, user input, and route display.
- **shade_data**: Mock dictionary for shade scores (to be replaced with Taipei tree/park GeoJSON).

## Future Improvements
- **Real Shade Data**: Integrate Taipei City’s tree/park data from [Taipei Open Data](https://data.taipei/) using GeoPandas.
- **Address Input**: Add OSM Nominatim API for converting addresses (e.g., "Taipei 101") to coordinates.
- **Phase 2 Features**:
  - Time-based shade calculation using `suncalc-py` for sun position.
  - Weather integration with OpenWeatherMap API to adjust shade scores (e.g., cloudy vs. sunny).
- **Visual Enhancements**: Overlay tree/park layers on the map and compare normal vs. shady routes.
- **Deployment**: Deploy to Vercel (frontend) and Heroku (backend) for public access.

## Notes for Taipei
- Focus on high-shade areas like Daan Forest Park or tree-lined streets (e.g., Dunhua South Road).
- Use Taipei’s open data for tree locations to improve shade score accuracy.
- Consider local OSRM server (via Docker) for faster routing with Taipei’s road network.
