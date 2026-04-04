from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from models import db, User, EmailOTP, generate_otp
from email_utils import send_otp_email, send_welcome_email
from datetime import datetime, timedelta
import re

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_mobile(mobile):
    """Validate mobile number (10 digits)"""
    pattern = r'^\d{10}$'
    return re.match(pattern, mobile) is not None

def validate_username(username):
    """Validate username (alphanumeric, underscore, 3-20 chars)"""
    pattern = r'^[a-zA-Z0-9_]{3,20}$'
    return re.match(pattern, username) is not None


@auth_bp.route('/request-otp', methods=['POST'])
def request_otp():
    """Request OTP for email verification during sign-up"""
    try:
        data = request.get_json()

        # Validate input
        if not data:
            return jsonify({'message': 'Request body is required'}), 400

        email = data.get('email', '').strip()

        if not email:
            return jsonify({'message': 'Email is required'}), 400

        # Validate email format
        if not validate_email(email):
            return jsonify({'message': 'Invalid email format'}), 400

        # Check if email already registered
        if User.query.filter_by(email=email).first():
            return jsonify({'message': 'Email already registered'}), 409

        # Check if there's a recent OTP request (throttle)
        recent_otp = EmailOTP.query.filter_by(email=email).filter(
            EmailOTP.created_at > datetime.utcnow() - timedelta(minutes=1)
        ).first()

        if recent_otp:
            return jsonify({'message': 'OTP already sent. Please wait before requesting another.'}), 429

        # Generate OTP
        otp = generate_otp()
        otp_expiry = datetime.utcnow() + timedelta(minutes=10)

        # Save OTP to database
        email_otp = EmailOTP(
            email=email,
            otp=otp,
            expires_at=otp_expiry
        )
        db.session.add(email_otp)
        db.session.commit()

        # Send OTP via email
        if send_otp_email(email, otp):
            return jsonify({
                'message': 'OTP sent successfully',
                'expires_in_minutes': 10
            }), 200
        else:
            return jsonify({'message': 'Failed to send OTP. Please try again.'}), 500

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 500


@auth_bp.route('/signup', methods=['POST'])
def signup():
    """Register a new user with email verification"""
    try:
        data = request.get_json()

        # Validate input
        required_fields = ['full_name', 'username', 'mobile_number', 'email', 'password', 'otp']
        if not data or not all(k in data for k in required_fields):
            return jsonify({'message': f'Missing required fields: {", ".join(required_fields)}'}), 400

        full_name = data.get('full_name', '').strip()
        username = data.get('username', '').strip()
        mobile_number = data.get('mobile_number', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '').strip()
        otp = data.get('otp', '').strip()

        # Validate inputs
        if not full_name or len(full_name) < 2:
            return jsonify({'message': 'Full name must be at least 2 characters'}), 400

        if not validate_username(username):
            return jsonify({'message': 'Username must be 3-20 characters (alphanumeric and underscore only)'}), 400

        if not validate_mobile(mobile_number):
            return jsonify({'message': 'Mobile number must be 10 digits'}), 400

        if not validate_email(email):
            return jsonify({'message': 'Invalid email format'}), 400

        if not password or len(password) < 6:
            return jsonify({'message': 'Password must be at least 6 characters'}), 400

        if not otp or len(otp) != 6:
            return jsonify({'message': 'Invalid OTP format'}), 400

        # Check if username already exists
        if User.query.filter_by(username=username).first():
            return jsonify({'message': 'Username already exists'}), 409

        # Check if email already exists
        if User.query.filter_by(email=email).first():
            return jsonify({'message': 'Email already registered'}), 409

        # Check if mobile already exists
        if User.query.filter_by(mobile_number=mobile_number).first():
            return jsonify({'message': 'Mobile number already registered'}), 409

        # Verify OTP
        email_otp = EmailOTP.query.filter_by(email=email, otp=otp).first()

        if not email_otp:
            return jsonify({'message': 'Invalid OTP'}), 400

        if not email_otp.is_valid():
            return jsonify({'message': 'OTP has expired'}), 400

        # Mark OTP as used
        email_otp.is_used = True
        db.session.commit()

        # Create new user
        user = User(
            username=username,
            email=email,
            full_name=full_name,
            mobile_number=mobile_number,
            email_verified=True
        )
        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        # Send welcome email
        send_welcome_email(email, full_name)

        return jsonify({
            'message': 'User registered successfully',
            'user': user.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'message': str(e)}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user with username/email and password"""
    try:
        data = request.get_json()

        if not data or not all(k in data for k in ['login', 'password']):
            return jsonify({'message': 'Missing login (username/email) or password'}), 400

        login_input = data.get('login', '').strip()
        password = data.get('password', '').strip()

        if not login_input or not password:
            return jsonify({'message': 'Login and password cannot be empty'}), 400

        # Find user by username or email
        user = User.query.filter(
            (User.username == login_input) | (User.email == login_input)
        ).first()

        if not user:
            return jsonify({'message': 'Invalid username/email or password'}), 401

        if not user.check_password(password):
            return jsonify({'message': 'Invalid username/email or password'}), 401

        # Check if email is verified
        if not user.email_verified:
            return jsonify({'message': 'Email not verified. Please verify your email first.'}), 403

        if not user.is_active:
            return jsonify({'message': 'Account is disabled'}), 403

        # Generate tokens
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)

        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict()
        }), 200

    except Exception as e:
        return jsonify({'message': str(e)}), 500


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token"""
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)

        if not user:
            return jsonify({'message': 'User not found'}), 404

        if not user.is_active:
            return jsonify({'message': 'Account is disabled'}), 403

        access_token = create_access_token(identity=user.id)

        return jsonify({
            'access_token': access_token
        }), 200

    except Exception as e:
        return jsonify({'message': str(e)}), 500


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    """Logout user (client-side token removal)"""
    return jsonify({'message': 'Logout successful'}), 200

