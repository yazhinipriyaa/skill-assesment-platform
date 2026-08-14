from flask import Blueprint, jsonify
from db import get_db

skills_bp = Blueprint('skills', __name__)

@skills_bp.route('/', methods=['GET'])
def get_skills():
    db = get_db()
    cur = db.cursor()
    cur.execute("SELECT id, name, category, description FROM skills")
    rows = cur.fetchall()
    cur.close()
    db.close()
    return jsonify([{'id': r[0], 'name': r[1], 'category': r[2], 'description': r[3]} for r in rows])
