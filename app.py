from flask import Flask, render_template, jsonify
import random

app = Flask(__name__, template_folder='templates', static_folder='static')

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/map')
def live_map():
    return render_template('map.html')

@app.route('/solutions')
def solutions():
    return render_template('solutions.html')

@app.route('/api/aqi')
def get_aqi():
    """Mock API endpoint for Pune areas"""
    areas = [
        {"name": "Kothrud", "lat": 18.5074, "lng": 73.8077},
        {"name": "Hinjewadi", "lat": 18.5913, "lng": 73.7389},
        {"name": "Camp", "lat": 18.5204, "lng": 73.8767},
        {"name": "Viman Nagar", "lat": 18.5679, "lng": 73.9143}
    ]
    
    data = []
    for area in areas:
        # Random AQI value for demonstration
        aqi_value = random.randint(30, 250)
        # Determine status/color
        if aqi_value <= 50:
            status = "Good"
            color = "#00e400"
        elif aqi_value <= 100:
            status = "Satisfactory"
            color = "#ffff00"
        elif aqi_value <= 200:
            status = "Moderate"
            color = "#ff7e00"
        else:
            status = "Poor"
            color = "#ff0000"
            
        data.append({
            "name": area["name"],
            "lat": area["lat"],
            "lng": area["lng"],
            "aqi": aqi_value,
            "status": status,
            "color": color
        })
        
    return jsonify(data)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
