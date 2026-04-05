/**
 * SwachhaCity Live AQI Satellite Map
 * High-resolution Esri Satellite imagery with live AQI data
 */

document.addEventListener('DOMContentLoaded', function() {
    // Center of Pune
    const puneCoord = [18.5204, 73.8567];
    const initialZoom = 12.5;

    // Initialize the map with full interaction capabilities
    const map = L.map('map', {
        zoomControl: true,
        scrollWheelZoom: true,
        tap: true
    }).setView(puneCoord, initialZoom);

    // Add Premium Satellite Tile Layer (Esri World Imagery)
    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}', {
        attribution: 'Tiles &copy; Esri &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community'
    }).addTo(map);

    // Add a subtle Dark Overlay to make the Satellite colors pop with our theme
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_only_labels/{z}/{x}/{y}{r}.png', {
        subdomains: 'abcd',
        maxZoom: 20
    }).addTo(map);

    // Fetch AQI data from the backend
    fetch('/api/aqi')
        .then(response => response.json())
        .then(data => {
            data.forEach(area => {
                // Add Glowing AQI Pulsar
                const circle = L.circle([area.lat, area.lng], {
                    color: area.color,
                    fillColor: area.color,
                    fillOpacity: 0.4,
                    weight: 2,
                    radius: 1200
                }).addTo(map);

                // Custom Popup Styling
                const popupContent = `
                    <div class="map-popup-premium">
                        <h4 style="margin: 0 0 5px 0; font-weight: 800; color: #0B2B26;">${area.name}</h4>
                        <div style="font-size: 24px; font-weight: 900; color: ${area.color};">${area.aqi}</div>
                        <div style="font-size: 10px; text-transform: uppercase; letter-spacing: 1px; font-weight: 700; opacity: 0.7;">AQI Status: ${area.status}</div>
                    </div>
                `;

                circle.bindPopup(popupContent, {
                    className: 'custom-gsap-popup',
                    closeButton: false
                });

                // Interactions
                circle.on('mouseover', function() {
                    this.openPopup();
                    gsap.to(this.options, { radius: 1500, fillOpacity: 0.6, duration: 0.3 });
                });

                circle.on('mouseout', function() {
                    this.closePopup();
                    gsap.to(this.options, { radius: 1200, fillOpacity: 0.4, duration: 0.3 });
                });
            });
        })
        .catch(err => console.error('Error fetching AQI:', err));
});
