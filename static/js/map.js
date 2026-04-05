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
                        <h4 style="margin: 0 0 10px 0; font-weight: 800; color: #000; font-size: 16px;">${area.name}</h4>
                        <div class="aqi-badge" style="background: ${area.color}22; color: ${area.color}; padding: 10px; border-radius: 12px; margin-bottom: 15px; border: 1px solid ${area.color}44;">
                            <div style="font-size: 10px; text-transform: uppercase; letter-spacing: 1.5px; font-weight: 700; opacity: 0.8; margin-bottom: 2px;">AQI Index</div>
                            <div style="font-size: 28px; font-weight: 900; line-height: 1;">${area.aqi}</div>
                            <div style="font-size: 11px; font-weight: 700; margin-top: 4px;">Status: ${area.status}</div>
                        </div>
                        <div class="weather-grid" style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; border-top: 1px solid rgba(0,0,0,0.05); pt: 10px;">
                            <div style="text-align: center;">
                                <div style="font-size: 10px; font-weight: 700; opacity: 0.5; text-transform: uppercase;">Temp</div>
                                <div style="font-size: 13px; font-weight: 800;">${area.temp}°C</div>
                            </div>
                            <div style="text-align: center;">
                                <div style="font-size: 10px; font-weight: 700; opacity: 0.5; text-transform: uppercase;">Humid</div>
                                <div style="font-size: 13px; font-weight: 800;">${area.humidity}%</div>
                            </div>
                            <div style="text-align: center;">
                                <div style="font-size: 10px; font-weight: 700; opacity: 0.5; text-transform: uppercase;">Wind</div>
                                <div style="font-size: 13px; font-weight: 800;">${area.wind}<span style="font-size: 8px;">km/h</span></div>
                            </div>
                        </div>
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

function toggleGuidelines() {
    const pane = document.getElementById('who-guidelines');
    if (pane.classList.contains('hidden')) {
        pane.classList.remove('hidden');
        gsap.fromTo(pane, { opacity: 0, x: 50, display: 'block' }, { opacity: 1, x: 0, duration: 0.5, ease: "power4.out" });
    } else {
        gsap.to(pane, { opacity: 0, x: 50, duration: 0.3, onComplete: () => pane.classList.add('hidden') });
    }
}
