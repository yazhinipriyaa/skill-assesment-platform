from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
CORS(app)

app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY')
app.config['JWT_ALGORITHM'] = 'HS256'
jwt = JWTManager(app)

@jwt.invalid_token_loader
def invalid_token_callback(error):
    print(f"Invalid token: {error}")
    return jsonify({'error': f'Invalid token: {error}'}), 422

@jwt.unauthorized_loader
def unauthorized_callback(error):
    print(f"Unauthorized: {error}")
    return jsonify({'error': f'Unauthorized: {error}'}), 401

@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_data):
    print("Token expired")
    return jsonify({'error': 'Token expired'}), 401

from routes.auth import auth_bp
from routes.skills import skills_bp
from routes.assessment import assessment_bp

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(skills_bp, url_prefix='/api/skills')
app.register_blueprint(assessment_bp, url_prefix='/api/assessment')

if __name__ == '__main__':
    app.run(debug=True, port=5000)
