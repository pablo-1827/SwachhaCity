from flask import Flask, render_template, jsonify
import random

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = 'swachha-city-premium-secret-123'

@app.route('/')
def home():
    from flask import session
    logged_in = 'username' in session
    return render_template('index.html', logged_in=logged_in)

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/logout')
def logout():
    from flask import session, redirect, url_for
    session.clear()
    return redirect(url_for('home'))

@app.route('/map')
def live_map():
    return render_template('map.html')

# Mock Database
USERS = {"test_user": "password123"}
PENDING_REGISTRATIONS = {}

@app.route('/signup')
def signup():
    return render_template('signup.html')

@app.route('/api/login', methods=['POST'])
def api_login():
    from flask import request, session
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if username in USERS and USERS[username] == password:
        session['username'] = username
        return jsonify({"success": True, "redirect": "/dashboard"})
    
    return jsonify({"success": False, "message": "Invalid credentials"}), 401

@app.route('/dashboard')
def dashboard():
    from flask import session, redirect, url_for
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')

@app.route('/api/signup/step1', methods=['POST'])
def signup_step1():
    from flask import request
    data = request.json
    username = data.get('username')
    
    if username in USERS:
        return jsonify({"success": False, "message": "Username already exists"}), 400
    
    # FOR TESTING: Hardcoded OTP 1234. In production, use random.randint(1000, 9999)
    otp = "1234"
    PENDING_REGISTRATIONS[username] = {
        "name": data.get('name'),
        "mobile": data.get('mobile'),
        "email": data.get('email'),
        "otp": otp
    }
    
    # In real app, send OTP via SMS/Email
    print(f"DEBUG: OTP for {username} is {otp}")
    
    return jsonify({"success": True, "message": "OTP sent", "method": data.get('method')})

@app.route('/api/signup/verify', methods=['POST'])
def signup_verify():
    from flask import request
    data = request.json
    username = data.get('username')
    otp_guess = data.get('otp')
    
    pending = PENDING_REGISTRATIONS.get(username)
    if not pending or pending['otp'] != otp_guess:
        return jsonify({"success": False, "message": "Invalid OTP"}), 400
    
    return jsonify({"success": True, "message": "OTP verified"})

@app.route('/api/signup/finalize', methods=['POST'])
def signup_finalize():
    from flask import request
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    if username not in PENDING_REGISTRATIONS:
        return jsonify({"success": False, "message": "Registration session expired"}), 400
        
    USERS[username] = password
    del PENDING_REGISTRATIONS[username]
    
    return jsonify({"success": True, "message": "Account created successfully!"})

@app.route('/solutions')
def solutions():
    return render_template('solutions.html')

@app.route('/api/aqi')
def get_aqi():
    """Mock API endpoint for Pune areas"""
    areas = [
        # Pune Areas
        {"name": "Kothrud", "lat": 18.5074, "lng": 73.8077},
        {"name": "Hinjewadi", "lat": 18.5913, "lng": 73.7389},
        {"name": "Camp", "lat": 18.5204, "lng": 73.8767},
        {"name": "Viman Nagar", "lat": 18.5679, "lng": 73.9143},
        {"name": "Wakad", "lat": 18.5993, "lng": 73.7625},
        {"name": "Baner", "lat": 18.5597, "lng": 73.7799},
        {"name": "Aundh", "lat": 18.5626, "lng": 73.8087},
        {"name": "Kharadi", "lat": 18.5510, "lng": 73.9350},
        {"name": "Hadapsar", "lat": 18.4995, "lng": 73.9256},
        {"name": "Koregaon Park", "lat": 18.5362, "lng": 73.8940},
        {"name": "Shivajinagar", "lat": 18.5306, "lng": 73.8474},
        {"name": "Erandwane", "lat": 18.5071, "lng": 73.8310},
        # PCMC Areas
        {"name": "Pimpri", "lat": 18.6298, "lng": 73.7997},
        {"name": "Chinchwad", "lat": 18.6276, "lng": 73.7831},
        {"name": "Akurdi", "lat": 18.6471, "lng": 73.7745},
        {"name": "Nigdi", "lat": 18.6575, "lng": 73.7656},
        {"name": "Bhosari", "lat": 18.6161, "lng": 73.8437},
        {"name": "Sangvi", "lat": 18.5905, "lng": 73.8185},
        {"name": "Moshi", "lat": 18.6710, "lng": 73.8516},
        {"name": "Ravet", "lat": 18.6465, "lng": 73.7441},
        {"name": "Kiwale", "lat": 18.6607, "lng": 73.7276},
        {"name": "Rahatani", "lat": 18.6015, "lng": 73.7850}
    ]
    
    data = []
    for area in areas:
        # Random data for demonstration
        aqi_value = random.randint(30, 250)
        temp = random.randint(24, 38)
        humidity = random.randint(40, 85)
        wind_speed = round(random.uniform(5, 25), 1)
        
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
            "color": color,
            "temp": temp,
            "humidity": humidity,
            "wind": wind_speed
        })
        
    return jsonify(data)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
