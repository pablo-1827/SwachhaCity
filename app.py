from flask import Flask, render_template, jsonify, request, session, redirect, url_for
import random
import sqlite3
import os
import requests
import smtplib
import uuid
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = 'swachha-city-premium-secret-123'

# Absolute path for the database
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'swachhacity.db')

# Abstract API - Email Verification
ABSTRACT_API_KEY = '0a342aee94bb3277539a86a851b5287c'

# SMTP Configuration (Update these with your credentials)
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USER = "your-email@gmail.com"  # e.g., 'swachhacity@gmail.com'
SMTP_PASSWORD = "your-app-password" # Use a Gmail App Password, not regular password
SMTP_FROM = "Swachha City <your-email@gmail.com>"

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def verify_email_quality(email):
    """Verify email quality using Abstract API."""
    if not ABSTRACT_API_KEY: return True
    try:
        url = f"https://emailvalidation.abstractapi.com/v1/?api_key={ABSTRACT_API_KEY}&email={email}"
        response = requests.get(url, timeout=10)
        data = response.json()
        if not data.get('is_valid_format', {}).get('value', True): return False, "Invalid format"
        if data.get('is_disposable_email', {}).get('value', False): return False, "Disposable email blocked"
        if data.get('deliverability') == 'UNDELIVERABLE': return False, "Email undeliverable"
        if float(data.get('quality_score', 0.5)) < 0.3: return False, "Low quality email"
        return True, "Valid"
    except:
        return True, "Check skipped"

def send_otp_email(target_email, otp):
    """Sends OTP via SMTP."""
    if SMTP_USER == "your-email@gmail.com":
        print(f"⚠️ SMTP not configured. OTP for {target_email} is {otp} (Terminal fallback)")
        return False

    try:
        msg = MIMEMultipart()
        msg['From'] = SMTP_FROM
        msg['To'] = target_email
        msg['Subject'] = f"Your Swachha City Verification Code: {otp}"

        body = f"""
        <h2>Welcome to Swachha City!</h2>
        <p>Your verification code is: <strong>{otp}</strong></p>
        <p>This code will expire in 10 minutes. Please do not share it with anyone.</p>
        <br>
        <p>Best Regards,<br>The Swachha City Team</p>
        """
        msg.attach(MIMEText(body, 'html'))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)
        
        print(f"✅ OTP email sent successfully to {target_email}")
        return True
    except Exception as e:
        print(f"❌ Failed to send OTP email: {e}")
        return False

@app.route('/')
def home():
    from flask import session
    logged_in = 'username' in session
    return render_template('index.html', logged_in=logged_in)

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/signup')
def signup():
    return render_template('signup.html')

@app.route('/logout')
def logout():
    from flask import session, redirect, url_for
    session.clear()
    return redirect(url_for('home'))

@app.route('/map')
def live_map():
    return render_template('map.html')

# Removed global PENDING_REGISTRATIONS dict for DB-based persistence

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()
    
    if user and check_password_hash(user['password'], password):
        session.permanent = True
        session['username'] = username
        session['role'] = user['role']
        return jsonify({"success": True, "redirect": "/dashboard"})
    
    return jsonify({"success": False, "message": "Invalid credentials"}), 401

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    user = conn.execute('SELECT points FROM users WHERE username = ?', (session['username'],)).fetchone()
    conn.close()
    
    return render_template('dashboard.html', 
                          role=session.get('role', 'citizen'),
                          user_points=user['points'] if user else 0)

@app.route('/api/signup/step1', methods=['POST'])
def signup_step1():
    data = request.json
    username = data.get('username')
    email = data.get('email', '').lower()
    
    # Step 0: Email Verification
    is_valid, msg = verify_email_quality(email)
    if not is_valid:
        return jsonify({"success": False, "message": f"Email Check Failed: {msg}"}), 400
    
    conn = get_db_connection()
    user = conn.execute('SELECT 1 FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()
    
    if user:
        return jsonify({"success": False, "message": "Username already exists"}), 400
    
    otp = str(random.randint(1000, 9999))
    
    # Send actual email
    send_otp_email(email, otp)
    
    conn = get_db_connection()
    conn.execute('''
        INSERT OR REPLACE INTO pending_registrations (username, name, mobile, email, role, otp)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (username, data.get('name'), data.get('mobile'), data.get('email'), data.get('role', 'citizen'), otp))
    conn.commit()
    conn.close()
    
    print(f"DEBUG: OTP for {username} is {otp}")
    return jsonify({"success": True, "message": "OTP sent", "method": data.get('method')})

@app.route('/api/signup/verify', methods=['POST'])
def signup_verify():
    data = request.json
    username = data.get('username')
    otp_guess = data.get('otp')
    
    conn = get_db_connection()
    pending = conn.execute('SELECT * FROM pending_registrations WHERE username = ?', (username,)).fetchone()
    
    if not pending or pending['otp'] != otp_guess:
        conn.close()
        return jsonify({"success": False, "message": "Invalid OTP"}), 400
    
    conn.close()
    return jsonify({"success": True, "message": "OTP verified"})

@app.route('/api/signup/finalize', methods=['POST'])
def signup_finalize():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    conn = get_db_connection()
    pending = conn.execute('SELECT * FROM pending_registrations WHERE username = ?', (username,)).fetchone()
    
    if not pending:
        conn.close()
        return jsonify({"success": False, "message": "Registration session expired"}), 400
        
    hashed_pw = generate_password_hash(password)
    
    conn.execute('INSERT INTO users (username, password, name, role) VALUES (?, ?, ?, ?)',
                 (username, hashed_pw, pending['name'], pending['role']))
    
    # Clean up pending registration
    conn.execute('DELETE FROM pending_registrations WHERE username = ?', (username,))
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "message": "Account created successfully!"})

# Community Drives Routes
@app.route('/drives')
def community_drives():
    logged_in = 'username' in session
    conn = get_db_connection()
    drives_rows = conn.execute('SELECT * FROM drives').fetchall()
    
    # Convert rows to serializable format and fetch participant count
    drives = []
    for row in drives_rows:
        drive = dict(row)
        p_count = conn.execute('SELECT COUNT(*) FROM participations WHERE drive_id = ?', (drive['id'],)).fetchone()[0]
        drive['participant_count'] = p_count
        drives.append(drive)
    
    conn.close()
    return render_template('community_drives.html', logged_in=logged_in, role=session.get('role'), drives=drives)

@app.route('/drives/create')
def create_drive_page():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('create_drive.html')

@app.route('/drives/<drive_id>')
def drive_details(drive_id):
    conn = get_db_connection()
    row = conn.execute('SELECT * FROM drives WHERE id = ?', (drive_id,)).fetchone()
    if not row:
        conn.close()
        return "Drive not found", 404
        
    drive = dict(row)
    # Fetch participant counts and check if current user joined
    p_rows = conn.execute('SELECT u.username FROM users u JOIN participations p ON u.id = p.user_id WHERE p.drive_id = ?', (drive_id,)).fetchall()
    drive['participants'] = [p['username'] for p in p_rows]
    
    conn.close()
    return render_template('drive_details.html', drive=drive, username=session.get('username'))

@app.route('/api/drives', methods=['GET'])
def api_get_drives():
    conn = get_db_connection()
    drives = [dict(row) for row in conn.execute('SELECT * FROM drives').fetchall()]
    conn.close()
    return jsonify(drives)

@app.route('/api/drives/create', methods=['POST'])
def api_create_drive():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    data = request.json
    conn = get_db_connection()
    # Get NGO real name
    ngo = conn.execute('SELECT name FROM users WHERE username = ?', (session['username'],)).fetchone()
    
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO drives (title, description, location, lat, lng, date, time, ngo_name, image, max_participants)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (data.get('title'), data.get('description'), data.get('location'), 
          data.get('lat'), data.get('lng'), data.get('date'), data.get('time'), 
          ngo['name'], data.get('image'), int(data.get('max_participants', 50))))
    
    drive_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "drive_id": drive_id})

@app.route('/api/drives/join', methods=['POST'])
def api_join_drive():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    drive_id = request.json.get('drive_id')
    
    conn = get_db_connection()
    user_id_row = conn.execute('SELECT id FROM users WHERE username = ?', (session['username'],)).fetchone()
    drive = conn.execute('SELECT max_participants FROM drives WHERE id = ?', (drive_id,)).fetchone()
    
    if not drive:
        conn.close()
        return jsonify({"success": False, "message": "Drive not found"}), 404
        
    curr_count = conn.execute('SELECT COUNT(*) FROM participations WHERE drive_id = ?', (drive_id,)).fetchone()[0]
    
    if curr_count >= drive['max_participants']:
        conn.close()
        return jsonify({"success": False, "message": "Drive is full"}), 400
        
    try:
        conn.execute('INSERT INTO participations (user_id, drive_id) VALUES (?, ?)', (user_id_row['id'], drive_id))
        conn.commit()
        
        # Add points to user for participating
        amount = 10
        conn.execute('UPDATE users SET points = points + ? WHERE id = ?', (amount, user_id_row['id']))
        # Record transaction
        conn.execute('INSERT INTO transactions (user_id, amount, type, action) VALUES (?, ?, ?, ?)',
                     (user_id_row['id'], amount, 'earn', 'drive_joined'))
        conn.commit()
        
        success = True
        message = "Successfully joined the drive!"
    except sqlite3.IntegrityError:
        success = False
        message = "Already joined"
    
    conn.close()
    return jsonify({"success": success, "message": message})

# Rewards & Reporting Engine
@app.route('/rewards')
def rewards_page():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template('rewards.html')

@app.route('/api/user/rewards', methods=['GET'])
def get_user_rewards():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    conn = get_db_connection()
    user = conn.execute('SELECT id, points FROM users WHERE username = ?', (session['username'],)).fetchone()
    
    if not user:
        conn.close()
        return jsonify({"success": False, "message": "User not found"}), 404
        
    transactions = [dict(row) for row in conn.execute(
        'SELECT * FROM transactions WHERE user_id = ? ORDER BY timestamp DESC', (user['id'],)
    ).fetchall()]
    
    conn.close()
    return jsonify({
        "success": True, 
        "points": user['points'],
        "transactions": transactions
    })

@app.route('/api/reports', methods=['POST'])
def submit_report():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    data = request.json
    conn = get_db_connection()
    user = conn.execute('SELECT id FROM users WHERE username = ?', (session['username'],)).fetchone()
    
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO reports (user_id, category, area, address, description, status)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (user['id'], data.get('category'), data.get('area'), data.get('address'), data.get('description'), 'pending'))
    
    report_id = cursor.lastrowid
    
    # Auto-verify for demonstration (In real app, this would be AI/Admin verified)
    # Give +50 Swachh-Coins as per PRD
    amount = 50
    conn.execute('UPDATE users SET points = points + ? WHERE id = ?', (amount, user['id']))
    conn.execute('INSERT INTO transactions (user_id, amount, type, action) VALUES (?, ?, ?, ?)',
                 (user['id'], amount, 'earn', 'report_verified'))
    
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "message": "Report submitted and verified!", "report_id": report_id})

@app.route('/api/redeem', methods=['POST'])
def redeem_reward():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    data = request.json
    item_id = data.get('item_id')
    cost = data.get('cost', 0)
    
    conn = get_db_connection()
    user = conn.execute('SELECT id, points FROM users WHERE username = ?', (session['username'],)).fetchone()
    
    if user['points'] < cost:
        conn.close()
        return jsonify({"success": False, "message": "Insufficient Swachh-Coins"}), 400
        
    conn.execute('UPDATE users SET points = points - ? WHERE id = ?', (cost, user['id']))
    conn.execute('INSERT INTO transactions (user_id, amount, type, action) VALUES (?, ?, ?, ?)',
                 (user['id'], cost, 'redeem', f'redeemed_{item_id}'))
    
    conn.commit()
    conn.close()
    
    return jsonify({"success": True, "message": "Reward redeemed successfully!"})

# Donation Engine ("Buy Us a Mask")
@app.route('/api/donate/initiate', methods=['POST'])
def initiate_donation():
    if 'username' not in session:
        return jsonify({"success": False, "message": "Login required"}), 401
    
    data = request.json
    amount = float(data.get('amount', 0))
    if amount <= 0:
        return jsonify({"success": False, "message": "Invalid amount"}), 400
    
    transaction_id = str(uuid.uuid4())
    
    conn = get_db_connection()
    user = conn.execute('SELECT id FROM users WHERE username = ?', (session['username'],)).fetchone()
    
    conn.execute('INSERT INTO donations (user_id, amount, transaction_id, status) VALUES (?, ?, ?, ?)',
                 (user['id'], amount, transaction_id, 'pending'))
    conn.commit()
    conn.close()
    
    # Mocking a payment gateway URL or token
    return jsonify({
        "success": True, 
        "transaction_id": transaction_id,
        "payment_token": f"PAY-{transaction_id[:8]}"
    })

@app.route('/api/donate/verify', methods=['POST'])
def verify_donation():
    data = request.json
    transaction_id = data.get('transaction_id')
    
    conn = get_db_connection()
    donation = conn.execute('SELECT * FROM donations WHERE transaction_id = ?', (transaction_id,)).fetchone()
    
    if not donation:
        conn.close()
        return jsonify({"success": False, "message": "Transaction not found"}), 404
    
    # Simulated payment verification
    conn.execute('UPDATE donations SET status = ? WHERE transaction_id = ?', ('success', transaction_id))
    
    # Impact Calculation (1 mask = 20 INR)
    masks_funded = int(donation['amount'] // 20)
    
    # Record as a transaction for user history too
    conn.execute('INSERT INTO transactions (user_id, amount, type, action) VALUES (?, ?, ?, ?)',
                 (donation['user_id'], donation['amount'], 'donate', 'buy_a_mask'))
    
    conn.commit()
    conn.close()
    
    return jsonify({
        "success": True, 
        "message": f"Successfully funded {masks_funded} masks!",
        "masks_funded": masks_funded
    })

@app.route('/api/donations/stats', methods=['GET'])
def get_donation_stats():
    conn = get_db_connection()
    total_row = conn.execute("SELECT SUM(amount) FROM donations WHERE status = 'success'").fetchone()
    total_raised = total_row[0] if total_row[0] else 0
    total_masks = int(total_raised // 20)
    conn.close()
    
    return jsonify({
        "total_raised": total_raised,
        "total_masks": total_masks
    })

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    """Rank NGOs by number of drives hosted, and then by total participation managed."""
    conn = get_db_connection()
    # Complex query to get leaderboard stats
    query = '''
        SELECT ngo_name, COUNT(*) as total_drives, 
        (SELECT COUNT(*) FROM participations p WHERE p.drive_id IN (SELECT d2.id FROM drives d2 WHERE d2.ngo_name = d.ngo_name)) as impact_score
        FROM drives d
        GROUP BY ngo_name
        ORDER BY total_drives DESC, impact_score DESC
        LIMIT 10
    '''
    leaderboard = [dict(row) for row in conn.execute(query).fetchall()]
    conn.close()
    return jsonify(leaderboard)

@app.route('/solutions')
def solutions():
    return render_template('solutions.html')

@app.route('/api/aqi')
def get_aqi():
    """Mock API endpoint for Pune areas"""
    # Main Sectors for AQI Map (Reduced for clarity)
    areas = [
        {"name": "Shivajinagar", "lat": 18.5306, "lng": 73.8474},
        {"name": "Deccan Gymkhana", "lat": 18.5133, "lng": 73.8415},
        {"name": "Camp", "lat": 18.5204, "lng": 73.8767},
        {"name": "Kothrud", "lat": 18.5074, "lng": 73.8077},
        {"name": "Viman Nagar", "lat": 18.5679, "lng": 73.9143},
        {"name": "Koregaon Park", "lat": 18.5362, "lng": 73.8940},
        {"name": "Hinjewadi", "lat": 18.5913, "lng": 73.7389},
        {"name": "Baner", "lat": 18.5597, "lng": 73.7799},
        {"name": "Aundh", "lat": 18.5626, "lng": 73.8087},
        {"name": "Kharadi", "lat": 18.5510, "lng": 73.9350},
        {"name": "Hadapsar", "lat": 18.4995, "lng": 73.9256},
        {"name": "Swargate", "lat": 18.5018, "lng": 73.8636},
        {"name": "Katraj", "lat": 18.4529, "lng": 73.8554},
        {"name": "Pimpri", "lat": 18.6298, "lng": 73.7997},
        {"name": "Chinchwad", "lat": 18.6276, "lng": 73.7831},
        {"name": "Wakad", "lat": 18.5993, "lng": 73.7625}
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
