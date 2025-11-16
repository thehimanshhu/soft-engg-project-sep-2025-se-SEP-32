from flask import current_app as app, jsonify, request, send_file
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from .models import db
import os
import uuid
from application.ai import speech_to_text, tts
from pydub import AudioSegment
import asyncio
from datetime import datetime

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
def ping():
    return "Pong!"


@app.route('/test-db')
def test_db():
    try:
        db.session.execute(text('SELECT 1'))
        return "Database connection successful!"
    except Exception as e:
        return f"Database connection failed: {e}"
    
