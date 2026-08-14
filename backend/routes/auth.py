from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
import bcrypt
import json
from db import get_db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.json
    name, email, password = data['name'], data['email'], data['password']
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    db = get_db()
    cur = db.cursor()
    try:
        cur.execute("INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)", (name, email, hashed))
        db.commit()
        return jsonify({'message': 'User registered successfully'}), 201
    except Exception:
        return jsonify({'error': 'Email already exists'}), 400
    finally:
        cur.close()
        db.close()

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.json
    email, password = data['email'], data['password']

    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT id, name, password_hash FROM users WHERE email = %s", (email,))
    user = cur.fetchone()
    cur.close()
    db.close()

    if user and bcrypt.checkpw(password.encode(), user[2].encode()):
        # Store identity as JSON string to avoid dict issue
        identity = json.dumps({'id': user[0], 'name': user[1]})
        token = create_access_token(identity=identity)
        return jsonify({'token': token, 'user': {'id': user[0], 'name': user[1]}})
    return jsonify({'error': 'Invalid credentials'}), 401
