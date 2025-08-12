<template>
  <div>
    <h1>Taipei City Shadow Route Planner</h1>
    <div>
      <input v-model="start" placeholder="Start (e.g.: Taipei 101)" />
      <input v-model="end" placeholder="End (e.g.: Taipei Main Station)" />
      <button @click="getRoute">Calculate Route</button>
    </div>
    <div id="map" style="height: 500px;"></div>
    <div v-if="result">
      <h3>Route Comparison</h3>
      <table>
        <tr>
          <th>Route Type</th>
          <th>Shade Coverage</th>
          <th>Distance (km)</th>
        </tr>
        <tr>
          <td>Shade-Optimized Route (Green)</td>
          <td>{{ (result.shade_route.shade_score * 100).toFixed(2) }}%</td>
          <td>{{ result.shade_route.distance.toFixed(2) }}</td>
        </tr>
        <tr>
          <td>Shortest Route (Red)</td>
          <td>{{ (result.shortest_route.shade_score * 100).toFixed(2) }}%</td>
          <td>{{ result.shortest_route.distance.toFixed(2) }}</td>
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
      shortestLayer: null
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
      // Simplified: Assume direct input of coordinates, actually need Nominatim API to convert address
      const startCoords = [25.033, 121.565]; // Taipei 101
      const endCoords = [25.047, 121.517];   // Taipei Main Station
      try {
        const response = await axios.post('http://localhost:8000/route', {
          start: startCoords,
          end: endCoords
        });
        this.result = response.data;

        // Remove old routes
        if (this.shadeLayer) this.map.removeLayer(this.shadeLayer);
        if (this.shortestLayer) this.map.removeLayer(this.shortestLayer);

        // Draw shade-optimized route (green)
        if (this.result.shade_route.path) {
          this.shadeLayer = L.polyline(this.result.shade_route.path, { color: 'green', weight: 5 }).addTo(this.map);
        }

        // Draw shortest route (red)
        if (this.result.shortest_route.path) {
          this.shortestLayer = L.polyline(this.result.shortest_route.path, { color: 'red', weight: 5, dashArray: '10, 10' }).addTo(this.map);
        }

        // Fit map to both routes
        if (this.shadeLayer || this.shortestLayer) {
          const group = L.featureGroup([this.shadeLayer, this.shortestLayer]).getBounds();
          this.map.fitBounds(group);
        } else {
          alert('No routes found');
        }
      } catch (error) {
        console.error('Error fetching routes:', error);
        alert('Failed to fetch routes');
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
table {
  margin-top: 10px;
  border-collapse: collapse;
  width: 100%;
  max-width: 600px;
}
th, td {
  border: 1px solid #ddd;
  padding: 8px;
  text-align: left;
}
th {
  background-color: #f2f2f2;
}
</style>
