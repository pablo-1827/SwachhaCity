document.addEventListener('DOMContentLoaded', function() {
    // Center of Pune
    const puneCoord = [18.5204, 73.8567];
    const initialZoom = 12;

    // Initialize the map
    const map = L.map('map').setView(puneCoord, initialZoom);

    // Add Satellite Tile Layer
    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
        attribution: 'Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community'
    }).addTo(map);

    // Fetch AQI data from the backend
    fetch('/api/aqi')
        .then(response => response.json())
        .then(data => {
            data.forEach(area => {
                // Determine a safe radius or color
                const circle = L.circle([area.lat, area.lng], {
                    color: area.color,
                    fillColor: area.color,
                    fillOpacity: 0.5,
                    radius: 800
                }).addTo(map);

                // Add a popup
                circle.bindPopup(`
                    <div style="color: #051F20; font-family: sans-serif;">
                        <strong>${area.name}</strong><br>
                        AQI: ${area.aqi}<br>
                        Status: ${area.status}
                    </div>
                `);

                // Interaction
                circle.on('mouseover', function(e) {
                    this.openPopup();
                });
            });
        })
        .catch(err => console.error('Error fetching AQI:', err));
});
