from flask import current_app as app, url_for, session, jsonify, request, send_file
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from .models import db, User, Role
from application.config import LocalDevelopmentConfig
from authlib.integrations.flask_client import OAuth
from flask_security.utils import hash_password,verify_password
from flask_security import login_user
from flasgger import swag_from
from flask import current_app as app
import os
import uuid
from application.ai import speech_to_text, tts
from pydub import AudioSegment
import asyncio
from datetime import datetime
from flask_security import roles_required, auth_required

oauth = OAuth(app)
google = oauth.register(
name='google',
client_id = LocalDevelopmentConfig.GOOGLE_CLIENT_ID,
client_secret=LocalDevelopmentConfig.GOOGLE_CLIENT_SECRET,
server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
client_kwargs={"scope": "openid email profile"}
)

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

QUESTIONS = [
    "Can you please introduce yourself?",
    "What programming languages do you know?",
    "Why do you want this job?",
    "Tell me about a challenge you solved in your last project."
]

WELCOME_MSG = "Hello! I am Tarika H R, your AI interviewer. Let's begin your interview."

sessions = {}

@app.route("/start_session", methods=["POST"])
@auth_required("token")
@roles_required("applicant")
@swag_from("swagger_specs/start_session.yml")
def start_session():
    try:
        session_id = str(uuid.uuid4())
        sessions[session_id] = {
            "q_index": 0,
            "conversation": []
        }
        return jsonify({
                "message": "Interview session created",
                "session_id": session_id
            }), 200
    except Exception as e:
        print("START_SESSION ERROR:", e)
        return jsonify({"error": "Internal server error"}), 500

@app.route("/get_question/<session_id>", methods=["GET"])
@auth_required("token")
@roles_required("applicant")
@swag_from("swagger_specs/get_question.yml")
def get_question(session_id):
    if session_id not in sessions:
        return jsonify({"error": "Invalid or expired session"}), 404
    session = sessions[session_id]
    welcome = request.args.get("welcome", default=0, type=int)

    if welcome == 1:
        question_text = WELCOME_MSG
    else:
        q_index = session["q_index"]
        if q_index >= len(QUESTIONS):
            return jsonify({
                    "message": "Interview completed",
                    "done": True
                }), 200
        question_text = QUESTIONS[q_index]
    try:
        audio_file = tts.generate_tts(question_text)
    except Exception as e:
        print("TTS ERROR:", e)
        return jsonify({"error": "Failed to generate audio"}), 500
    return send_file(audio_file, mimetype="audio/mpeg")

@app.route("/submit_audio/<session_id>", methods=["POST"])
@auth_required("token")
@roles_required("applicant")
@swag_from("swagger_specs/submit_audio.yml")
def submit_audio(session_id):
    if session_id not in sessions:
        return jsonify({"error": "Invalid or expired session"}), 404

    session = sessions[session_id]

    file = request.files.get("file")
    if not file:
        return jsonify({"error": "No audio file uploaded"}), 400
    
    if file.filename == "":
        return jsonify({"error": "Invalid file name"}), 400

    webm_path = f"{DATA_DIR}/{uuid.uuid4()}.webm"
    file.save(webm_path)

    if os.path.getsize(webm_path) == 0:
        return jsonify({"error": "Uploaded file is empty"}), 400

    wav_path = webm_path.replace(".webm", ".wav")
    audio = AudioSegment.from_file(webm_path, format="webm")
    audio.export(wav_path, format="wav")
    try:
        candidate_text = speech_to_text.transcribe_audio(wav_path)
    except Exception as e:
        print("TRANSCRIBE ERROR:", e)
        return jsonify({"error": "Failed to transcribe audio"}), 500

    q_index = session["q_index"]
    question_text = QUESTIONS[q_index]

    session["conversation"].append({
        "question": question_text,
        "candidate_text": candidate_text,
        "timestamp": datetime.utcnow().isoformat()
    })

    # Move to next question
    session["q_index"] += 1
    next_question = session["q_index"] < len(QUESTIONS)

    return jsonify({
        "message": "Answer processed successfully",
        "transcription": candidate_text,
        "next_question": next_question
    }), 200

@app.route('/ping')
@auth_required("token")
@swag_from("swagger_specs/ping.yml")
def ping():
    return "Pong!"


@app.route('/test-db')
def test_db():
    try:
        db.session.execute(text('SELECT 1'))
        return "Database connection successful!"
    except Exception as e:
        return f"Database connection failed: {e}"

@app.route('/login/google/<role>')
def google_login(role):
    allowed_roles = ["hr", "applicant", "support"]
    if role not in allowed_roles:
        return jsonify({"error": "Invalid role"}), 400
    session["role"] = role
    redirect_uri = url_for('google_callback', _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route('/login/google/authorized')
def google_callback():
    token = google.authorize_access_token()
    user_info = google.userinfo()
    role_name = session.pop("role", "hr")
    print(token)
    print(user_info)
    print(role_name)
    user = User.query.filter_by(email=user_info["email"]).first()
    role = Role.query.filter_by(name=role_name).first()
    if not user:
        user = app.security.datastore.create_user(
                email=user_info["email"],
                name=user_info.get("name"),
                google_id=user_info["sub"],
                password=hash_password("google-oauth"),
                active=True,
            )
    user.roles.append(role)
    db.session.add(user)
    db.session.commit()
    login_user(user)
    token = user.get_auth_token()

    return jsonify({
            "message": "Google login successful",
            "token": token,
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "roles" : [r.name for r in user.roles]
            }
        }), 200

@app.route("/api/login", methods=["POST"])
@swag_from("swagger_specs/login.yml")
def api_login():
    
    req = request.get_json()
    print(req)
    email = req.get("email")
    password = req.get("password")
    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "User not found"}), 404
    if not verify_password(password, user.password):
        return jsonify({"error": "Invalid password"}), 401
    login_user(user)
    token = user.get_auth_token()
    return jsonify({
            "message": "Login successful",
            "token": token,
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "roles": [r.name for r in user.roles]
            }
        }), 200


@app.route("/api/register", methods=["POST"])
@swag_from("swagger_specs/register.yml")
def register_user():
    user_data = request.get_json()
    email = user_data.get("email")
    password = user_data.get("password")
    name = user_data.get("name")
    role_name = user_data.get("role", "hr")
    if not email or not password:
        return jsonify({"error": "Email and password are required"}), 400

    if app.security.datastore.find_user(email=email):
        return jsonify({"error": "User already exists"}), 409
    role = Role.query.filter_by(name=role_name).first()
    user = app.security.datastore.create_user(
        email=email,
        password=hash_password(password),
        name=name,
        active=True,
    )
    user.roles.append(role)
    db.session.commit()
    return jsonify({
        "message": "Registration successful",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "roles": [r.name for r in user.roles],
        }
    }), 201