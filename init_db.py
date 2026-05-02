import sqlite3
from werkzeug.security import generate_password_hash

def init_db():
    conn = sqlite3.connect('swachhacity.db')
    cursor = conn.cursor()

    # Create Users Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        name TEXT NOT NULL,
        email TEXT,
        phone TEXT,
        role TEXT NOT NULL DEFAULT 'citizen',
        points INTEGER DEFAULT 0
    )
    ''')

    # Create Drives Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS drives (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT NOT NULL,
        location TEXT NOT NULL,
        lat REAL NOT NULL,
        lng REAL NOT NULL,
        date TEXT NOT NULL,
        time TEXT NOT NULL,
        ngo_name TEXT NOT NULL,
        image TEXT,
        status TEXT DEFAULT 'upcoming',
        max_participants INTEGER DEFAULT 50
    )
    ''')

    # Create Participations Table (Joining table)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS participations (
        user_id INTEGER,
        drive_id INTEGER,
        FOREIGN KEY (user_id) REFERENCES users (id),
        FOREIGN KEY (drive_id) REFERENCES drives (id),
        PRIMARY KEY (user_id, drive_id)
    )
    ''')

    # Create Pending Registrations Table (Persistence during signup)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS pending_registrations (
        username TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        mobile TEXT,
        email TEXT,
        role TEXT NOT NULL,
        otp TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # Create Reports Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS reports (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        category TEXT NOT NULL,
        area TEXT NOT NULL,
        address TEXT,
        description TEXT,
        media_path TEXT,
        status TEXT DEFAULT 'pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    # Create Transactions Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        amount INTEGER NOT NULL,
        type TEXT NOT NULL,
        action TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    # Create Donations Table (Micro-donations for "Buy Us a Mask")
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS donations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        amount REAL NOT NULL,
        transaction_id TEXT UNIQUE NOT NULL,
        status TEXT DEFAULT 'pending',
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    # Create Feedback Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        category TEXT NOT NULL,
        content TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users (id)
    )
    ''')

    # Create Report Votes Table (for Priority Voting)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS report_votes (
        report_id INTEGER,
        user_id INTEGER,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (report_id) REFERENCES reports (id),
        FOREIGN KEY (user_id) REFERENCES users (id),
        PRIMARY KEY (report_id, user_id)
    )
    ''')

    # Create Drive Proposals Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS drive_proposals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        report_id INTEGER,
        proposed_by INTEGER,
        proposed_date TEXT NOT NULL,
        proposed_time TEXT NOT NULL,
        status TEXT DEFAULT 'pending',
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (report_id) REFERENCES reports (id),
        FOREIGN KEY (proposed_by) REFERENCES users (id)
    )
    ''')

    # Seed Initial Data
    # 1. Users
    users = [
        ('citizen_01', generate_password_hash('password123'), 'Aman Shinde', 'citizen', 'aman@example.com', '+91 9876543210'),
        ('pune_ngo', generate_password_hash('pune'), 'Pune Green Enforcers', 'NGO', 'pune_ngo@example.com', '+91 9876543211'),
        ('eco_guard', generate_password_hash('eco'), 'EcoGuardians Pune', 'NGO', 'eco_guard@example.com', '+91 9876543212')
    ]
    
    for user in users:
        try:
            cursor.execute('INSERT INTO users (username, password, name, role, email, phone) VALUES (?, ?, ?, ?, ?, ?)', user)
        except sqlite3.IntegrityError:
            pass # Already exists

    # 2. Drives
    drives = [
        ('Mutha Riverfront Cleanup', 'Massive cleanup drive at the Mutha river banks to remove plastic waste and industrial debris.', 
         'Mutha River, Shivajinagar', 18.5306, 73.8474, '2026-04-15', '07:00 AM', 'Pune Green Enforcers', 
         '/static/images/mula_mutha_riverfront.jpg', 'upcoming', 50),
        ('Baner Hill Plantation', 'Planting native tree species to restore the green cover of Baner Hills.', 
         'Baner Hill, Pune', 18.5597, 73.7799, '2026-04-20', '08:30 AM', 'EcoGuardians Pune', 
         'https://images.unsplash.com/photo-1542601906990-b4d3fb778b09?auto=format&fit=crop&q=80&w=1000', 'upcoming', 100),
        ('Zero-Waste Awareness', 'Educational workshop and community waste sorting operation.', 
         'Kharadi IT Park, Pune', 18.5510, 73.9350, '2026-04-25', '10:00 AM', 'EcoGuardians Pune', 
         '/static/images/zero_waste_awareness.jpg', 'upcoming', 80)
    ]

    cursor.execute('SELECT COUNT(*) FROM drives')
    if cursor.fetchone()[0] == 0:
        cursor.executemany('''
            INSERT INTO drives (title, description, location, lat, lng, date, time, ngo_name, image, status, max_participants)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', drives)

    conn.commit()
    conn.close()
    print("Database initialized successfully.")

if __name__ == '__main__':
    init_db()
