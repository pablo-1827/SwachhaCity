
from dotenv import load_dotenv
load_dotenv()
from flask import Flask, jsonify
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity
from flask_cors import CORS
from dotenv import load_dotenv
import os

from config import config_dict
from models import db, User, EmailOTP
from routes_auth import auth_bp

# Load environment variables
load_dotenv()

def create_app(config_name='development'):
    """Application factory"""
    app = Flask(__name__)

    # Load configuration
    app.config.from_object(config_dict.get(config_name, config_dict['development']))

    # Initialize extensions
    db.init_app(app)
    jwt = JWTManager(app)
    CORS(app)

    # Register blueprints
    app.register_blueprint(auth_bp)

    # Home route (public)
    @app.route('/', methods=['GET'])
    def home():
        """Public home page"""
        return jsonify({
            'message': 'Welcome to Swachha City API',
            'version': '2.0.0',
            'endpoints': {
                'request-otp': '/api/auth/request-otp (POST)',
                'signup': '/api/auth/signup (POST)',
                'login': '/api/auth/login (POST)',
                'refresh': '/api/auth/refresh (POST)',
                'logout': '/api/auth/logout (POST)',
                'profile': '/api/profile (GET - requires auth)'
            }
        }), 200

    # Protected home route
    @app.route('/api/home', methods=['GET'])
    @jwt_required()
    def protected_home():
        """Protected home page - requires authentication"""
        user_id = get_jwt_identity()
        user = User.query.get(user_id)

        if not user:
            return jsonify({'message': 'User not found'}), 404

        return jsonify({
            'message': f'Welcome, {user.full_name}!',
            'user': user.to_dict()
        }), 200

    # Get current user profile
    @app.route('/api/profile', methods=['GET'])
    @jwt_required()
    def get_profile():
        """Get current user profile"""
        user_id = get_jwt_identity()
        user = User.query.get(user_id)

        if not user:
            return jsonify({'message': 'User not found'}), 404

        return jsonify(user.to_dict()), 200

    # Create database tables
    with app.app_context():
        db.create_all()

    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'message': 'Endpoint not found'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'message': 'Internal server error'}), 500

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
