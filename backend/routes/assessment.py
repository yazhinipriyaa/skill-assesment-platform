from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from google import genai
from google.auth.credentials import AnonymousCredentials
from db import get_db
import json, os, traceback
from datetime import datetime

assessment_bp = Blueprint('assessment', __name__)

def get_client():
    key = os.getenv('GEMINI_API_KEY')
    print(f"Using key starting with: {key[:6]}..." if key else "NO API KEY FOUND")
    # New AQ... auth keys need http_options with api_version
    if key and key.startswith('AQ.'):
        return genai.Client(
            api_key=key,
            http_options={'api_version': 'v1alpha'}
        )
    return genai.Client(api_key=key)

def get_user(identity):
    if isinstance(identity, dict):
        return identity
    return json.loads(identity)

def generate_questions(skill_name, num_questions=5):
    prompt = f"""Generate {num_questions} multiple choice questions to assess {skill_name} skills.
Return ONLY a valid JSON array with no extra text, no markdown, no code blocks:
[{{
  "question": "question text",
  "options": ["A) option1", "B) option2", "C) option3", "D) option4"],
  "correct_answer": "A",
  "difficulty": "easy"
}}]"""
    client = get_client()
    response = client.models.generate_content(model='models/gemini-3.5-flash', contents=prompt)
    text = response.text.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
    return json.loads(text.strip())

def generate_feedback(skill_name, score, total):
    percentage = (score / total) * 100
    prompt = f"A user scored {score}/{total} ({percentage:.0f}%) on a {skill_name} assessment. Give brief personalized feedback (2-3 sentences) with improvement suggestions. Return plain text only."
    client = get_client()
    response = client.models.generate_content(model='models/gemini-3.5-flash', contents=prompt)
    return response.text.strip()

@assessment_bp.route('/start', methods=['POST'])
@jwt_required()
def start_assessment():
    try:
        user = get_user(get_jwt_identity())
        print(f"User: {user}")
        skill_id = request.json['skill_id']

        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT name FROM skills WHERE id = %s", (skill_id,))
        skill = cur.fetchone()
        if not skill:
            cur.close()
            db.close()
            return jsonify({'error': 'Skill not found'}), 404

        skill_name = skill[0]
        print(f"Generating questions for: {skill_name}")

        questions = generate_questions(skill_name)
        print(f"Generated {len(questions)} questions successfully")

        cur.execute(
            "INSERT INTO assessments (user_id, skill_id, total_questions) VALUES (%s, %s, %s)",
            (user['id'], skill_id, len(questions))
        )
        db.commit()
        assessment_id = cur.lastrowid

        for q in questions:
            cur.execute(
                "INSERT INTO questions (assessment_id, question_text, options, correct_answer, difficulty) VALUES (%s, %s, %s, %s, %s)",
                (assessment_id, q['question'], json.dumps(q['options']), q['correct_answer'], q['difficulty'])
            )
        db.commit()

        cur.execute("SELECT id, question_text, options, difficulty FROM questions WHERE assessment_id = %s", (assessment_id,))
        rows = cur.fetchall()
        cur.close()
        db.close()

        return jsonify({
            'assessment_id': assessment_id,
            'skill': skill_name,
            'questions': [{'id': r[0], 'question': r[1], 'options': json.loads(r[2]), 'difficulty': r[3]} for r in rows]
        })
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@assessment_bp.route('/submit', methods=['POST'])
@jwt_required()
def submit_assessment():
    try:
        data = request.json
        assessment_id = data['assessment_id']
        answers = data['answers']

        db = get_db()
        cur = db.cursor()
        correct = 0

        for ans in answers:
            cur.execute("SELECT correct_answer FROM questions WHERE id = %s", (ans['question_id'],))
            row = cur.fetchone()
            is_correct = bool(row and row[0] == ans['answer'])
            if is_correct:
                correct += 1
            cur.execute(
                "UPDATE questions SET user_answer = %s, is_correct = %s WHERE id = %s",
                (ans['answer'], is_correct, ans['question_id'])
            )

        cur.execute("SELECT total_questions, skill_id FROM assessments WHERE id = %s", (assessment_id,))
        assessment = cur.fetchone()
        total = assessment[0]
        skill_id = assessment[1]

        cur.execute("SELECT name FROM skills WHERE id = %s", (skill_id,))
        skill_name = cur.fetchone()[0]

        score = round((correct / total) * 100, 2)
        try:
            feedback = generate_feedback(skill_name, correct, total)
        except Exception:
            feedback = f"You scored {correct}/{total}. Keep practicing to improve your {skill_name} skills."

        cur.execute(
            "UPDATE assessments SET score = %s, correct_answers = %s, ai_feedback = %s, status = 'completed', completed_at = %s WHERE id = %s",
            (score, correct, feedback, datetime.now(), assessment_id)
        )
        db.commit()
        cur.close()
        db.close()

        return jsonify({'score': score, 'correct': correct, 'total': total, 'feedback': feedback})
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@assessment_bp.route('/history', methods=['GET'])
@jwt_required()
def get_history():
    user = get_user(get_jwt_identity())
    db = get_db()
    cur = db.cursor()
    cur.execute("""
        SELECT a.id, s.name, a.score, a.correct_answers, a.total_questions, a.ai_feedback, a.completed_at
        FROM assessments a JOIN skills s ON a.skill_id = s.id
        WHERE a.user_id = %s AND a.status = 'completed'
        ORDER BY a.completed_at DESC
    """, (user['id'],))
    rows = cur.fetchall()
    cur.close()
    db.close()
    return jsonify([{
        'id': r[0], 'skill': r[1], 'score': r[2],
        'correct': r[3], 'total': r[4], 'feedback': r[5],
        'date': str(r[6])
    } for r in rows])
