<template>
  <div>
    <h1>Taipei City Shadow Route Planner</h1>
    <div>
      <input v-model="start" placeholder="Start (e.g.: Taipei 101)" />
      <input v-model="end" placeholder="End (e.g.: Taipei Main Station)" />
      <button @click="getRoute">Calculate Route</button>
    </div>
    <div id="map" style="height: 500px;"></div>
    <p v-if="result">Shade Coverage: {{ (result.shade_score * 100).toFixed(2) }}%</p>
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
      routeLayer: null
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

        // Draw route (assume path is a sequence of coordinates)
        if (this.routeLayer) this.map.removeLayer(this.routeLayer);

        // Draw new route from coordinates
        if (this.result.path) {
          this.routeLayer = L.polyline(this.result.path, { color: 'green', weight: 5 }).addTo(this.map);
          this.map.fitBounds(this.routeLayer.getBounds());
        } else {
          alert('No route found');
        }
      } catch (error) {
        console.error('Error fetching route:', error);
        alert('Failed to fetch route');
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
</style>