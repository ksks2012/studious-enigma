<template>
  <div>
    <h1>Taipei City Shadow Route Planner</h1>
    <div>
      <input 
        v-model="start" 
        placeholder="Start (e.g.: 台北車站, Taipei 101, or 25.033,121.565)" 
        style="width: 300px; margin-right: 10px; padding: 8px;"
      />
      <input 
        v-model="end" 
        placeholder="End (e.g.: 西門町, Ximending, or 25.042,121.507)" 
        style="width: 300px; margin-right: 10px; padding: 8px;"
      />
      <button @click="getRoute" style="padding: 8px 16px;">Calculate Route</button>
    </div>
    
    <div v-if="result" style="margin: 20px 0;">
      <p><strong>📍 Route calculated successfully!</strong></p>
      <p>🟢 <strong>Green line</strong>: Shade-optimized route (better shade coverage)</p>
      <p>🔴 <strong>Red line</strong>: Shortest route (minimal distance)</p>
    </div>
    <div id="map" style="height: 500px;"></div>
    <div v-if="result">
      <h3>Route Comparison</h3>
      <table>
        <tr>
          <th>Route Type</th>
          <th>Shade Coverage</th>
          <th>Distance (km)</th>
          <th>Improvement</th>
        </tr>
        <tr class="shade-route">
          <td>🟢 Shade-Optimized Route</td>
          <td>{{ (result.shade_route.shade_score * 100).toFixed(2) }}%</td>
          <td>{{ result.shade_route.distance.toFixed(2) }}</td>
          <td>{{ getShadeImprovement() }}</td>
        </tr>
        <tr class="shortest-route">
          <td>🔴 Shortest Route</td>
          <td>{{ (result.shortest_route.shade_score * 100).toFixed(2) }}%</td>
          <td>{{ result.shortest_route.distance.toFixed(2) }}</td>
          <td>{{ getDistanceComparison() }}</td>
        </tr>
      </table>
    </div>
  </div>
</template>

<script>
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import axios from 'axios';

export default {
  data() {
    return {
      start: '',
      end: '',
      result: null,
      map: null,
      shadeLayer: null,
      shortestLayer: null,
      startMarker: null,
      endMarker: null
    };
  },
  mounted() {
    // Initialize map
    this.map = L.map('map').setView([25.033, 121.565], 13);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '&copy; OpenStreetMap contributors'
    }).addTo(this.map);
  },
  methods: {
    async getRoute() {
      if (!this.start || !this.end) {
        alert('Please enter both start and end locations');
        return;
      }

      try {
        // Parse input - can be coordinates or place names
        const startInput = this.parseInput(this.start);
        const endInput = this.parseInput(this.end);

        const response = await axios.post('http://localhost:8000/route', {
          start: startInput,
          end: endInput
        });
        this.result = response.data;

        // Remove old routes
        if (this.shadeLayer) this.map.removeLayer(this.shadeLayer);
        if (this.shortestLayer) this.map.removeLayer(this.shortestLayer);

        // Draw shade-optimized route (green)
        if (this.result.shade_route.path) {
          this.shadeLayer = L.polyline(this.result.shade_route.path, { 
            color: 'green', 
            weight: 5,
            opacity: 0.8 
          }).addTo(this.map);
          this.shadeLayer.bindPopup(`Shade-Optimized Route<br>Shade: ${(this.result.shade_route.shade_score * 100).toFixed(1)}%<br>Distance: ${this.result.shade_route.distance.toFixed(2)} km`);
        }

        // Draw shortest route (red)
        if (this.result.shortest_route.path) {
          this.shortestLayer = L.polyline(this.result.shortest_route.path, { 
            color: 'red', 
            weight: 5, 
            dashArray: '10, 10',
            opacity: 0.8 
          }).addTo(this.map);
          this.shortestLayer.bindPopup(`Shortest Route<br>Shade: ${(this.result.shortest_route.shade_score * 100).toFixed(1)}%<br>Distance: ${this.result.shortest_route.distance.toFixed(2)} km`);
        }

        // Add start and end markers
        this.addMarkers();

        // Fit map to routes
        if (this.shadeLayer || this.shortestLayer) {
          const group = L.featureGroup([this.shadeLayer, this.shortestLayer]);
          this.map.fitBounds(group.getBounds(), { padding: [20, 20] });
        }

      } catch (error) {
        console.error('Error fetching routes:', error);
        if (error.response && error.response.data && error.response.data.detail) {
          alert(`Error: ${error.response.data.detail}`);
        } else {
          alert('Failed to fetch routes. Please check your inputs.');
        }
      }
    },

    parseInput(input) {
      // Try to parse as coordinates first (format: "lat,lon" or "lat, lon")
      const coordsMatch = input.trim().match(/^(-?\d+\.?\d*)\s*,\s*(-?\d+\.?\d*)$/);
      if (coordsMatch) {
        const lat = parseFloat(coordsMatch[1]);
        const lon = parseFloat(coordsMatch[2]);
        // Validate coordinate ranges
        if (lat >= -90 && lat <= 90 && lon >= -180 && lon <= 180) {
          return [lat, lon];
        }
      }
      
      // Otherwise treat as place name
      return input.trim();
    },

    addMarkers() {
      // Remove existing markers
      if (this.startMarker) this.map.removeLayer(this.startMarker);
      if (this.endMarker) this.map.removeLayer(this.endMarker);

      // Add start marker (green)
      if (this.result.shortest_route.path && this.result.shortest_route.path.length > 0) {
        const startPoint = this.result.shortest_route.path[0];
        this.startMarker = L.marker(startPoint, {
          icon: L.divIcon({
            className: 'start-marker',
            html: '<div style="background-color: green; color: white; border-radius: 50%; width: 30px; height: 30px; display: flex; align-items: center; justify-content: center; font-weight: bold;">S</div>',
            iconSize: [30, 30]
          })
        }).addTo(this.map);
        this.startMarker.bindPopup(`Start: ${this.start}`);
      }

      // Add end marker (red)
      if (this.result.shortest_route.path && this.result.shortest_route.path.length > 0) {
        const endPoint = this.result.shortest_route.path[this.result.shortest_route.path.length - 1];
        this.endMarker = L.marker(endPoint, {
          icon: L.divIcon({
            className: 'end-marker',
            html: '<div style="background-color: red; color: white; border-radius: 50%; width: 30px; height: 30px; display: flex; align-items: center; justify-content: center; font-weight: bold;">E</div>',
            iconSize: [30, 30]
          })
        }).addTo(this.map);
        this.endMarker.bindPopup(`End: ${this.end}`);
      }
    },

    getShadeImprovement() {
      if (!this.result) return '';
      const improvement = this.result.shade_route.shade_score - this.result.shortest_route.shade_score;
      if (improvement > 0.01) {
        return `+${(improvement * 100).toFixed(1)}% better shade`;
      } else if (improvement < -0.01) {
        return `${(improvement * 100).toFixed(1)}% worse shade`;
      } else {
        return 'Similar shade';
      }
    },

    getDistanceComparison() {
      if (!this.result) return '';
      const difference = this.result.shortest_route.distance - this.result.shade_route.distance;
      if (Math.abs(difference) < 0.01) {
        return 'Same route';
      } else if (difference > 0) {
        return `${difference.toFixed(2)} km shorter`;
      } else {
        return `${Math.abs(difference).toFixed(2)} km longer`;
      }
    }
  }
};
</script>

<style>
/* Fix Leaflet marker icon */
.leaflet-marker-icon, .leaflet-marker-shadow {
  background-image: url('https://unpkg.com/leaflet@1.9.3/dist/images/marker-icon.png');
}

body {
  font-family: Arial, sans-serif;
  margin: 20px;
}

h1 {
  color: #2c3e50;
  text-align: center;
  margin-bottom: 30px;
}

table {
  margin-top: 20px;
  border-collapse: collapse;
  width: 100%;
  max-width: 800px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

th, td {
  border: 1px solid #ddd;
  padding: 12px;
  text-align: left;
}

th {
  background-color: #f8f9fa;
  font-weight: bold;
  color: #495057;
}

.shade-route {
  background-color: #d4edda;
}

.shortest-route {
  background-color: #f8d7da;
}

.shade-route:hover {
  background-color: #c3e6cb;
}

.shortest-route:hover {
  background-color: #f1aeb5;
}

#map {
  border: 2px solid #dee2e6;
  border-radius: 8px;
  margin: 20px 0;
}

input {
  border: 1px solid #ced4da;
  border-radius: 4px;
  font-size: 14px;
}

button {
  background-color: #007bff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: background-color 0.2s;
}

button:hover {
  background-color: #0056b3;
}

.start-marker, .end-marker {
  font-size: 12px;
}
</style>
