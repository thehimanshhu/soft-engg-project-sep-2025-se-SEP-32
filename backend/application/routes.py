from flask import current_app as app, url_for, request, session, jsonify, send_file, redirect
from flask_security import auth_required, current_user, roles_required
from sqlalchemy import text
from werkzeug.utils import secure_filename
import os
import uuid
import logging
from datetime import datetime, timedelta
from sqlalchemy.exc import IntegrityError

# Configure logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)
from .models import db, Application, JobPost, ResumeParsingData, User, Role, AiScreeningTest, CandidateTestResult , InterviewSchedule, Profile
from application.config import LocalDevelopmentConfig
from .services.resume_parser import ResumeParserService
from .services.jd_generator import JDGeneratorService
from .services.autofillForm import AutofillFormService
from .storage import upload_resume_file, get_signed_resume_url
from authlib.integrations.flask_client import OAuth
from flask_security.utils import hash_password,verify_password
from flask_security import login_user
from flasgger import swag_from
from application.ai import speech_to_text, tts
from pydub import AudioSegment
import asyncio
import traceback
from .services.question_generator import generate_screening_questions
from .services.answer_scoring import score_answer
from .services.final_result import save_final_screening_result
from .services.generate_followup_question import generate_followup_question
from .services.generate_initial_question import generate_initial_question

oauth = OAuth(app)
oauth_callback_store = {}
google = oauth.register(
name='google',
client_id = LocalDevelopmentConfig.GOOGLE_CLIENT_ID,
client_secret=LocalDevelopmentConfig.GOOGLE_CLIENT_SECRET,
server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
client_kwargs={"scope": "openid email profile"}
)

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

WELCOME_MSG = "Hello! I am Tarika H R, your AI interviewer. Let's begin your interview."

sessions = {}

@app.route("/start_session", methods=["POST"])
@auth_required("token")
@roles_required("applicant")
@swag_from("swagger_specs/start_session.yaml")
def start_session():
    try:
        payload = request.json or {}
        test_result_id = payload.get("test_result_id")

        if not test_result_id:
            return jsonify({"error": "test_result_id is required"}), 400

        test_result = CandidateTestResult.query.get(test_result_id)
        if not test_result:
            return jsonify({"error": "Candidate test result not found"}), 404

        application = Application.query.get(test_result.application_id)
        if not application:
            return jsonify({"error": "No application linked to this test"}), 400

        resume_data = application.resumeparsingdata.ai_output_structured
        ai_test = AiScreeningTest.query.get(test_result.test_id)

        if not ai_test:
            return jsonify({"error": "AI screening test not found"}), 404

        job = JobPost.query.get(application.job_id)
        if not job:
            return jsonify({"error": "Job post not found"}), 404

    
        questions = []
        try:
            first_q = generate_initial_question(
                job_data=job.generated_jd,
                resume_data=resume_data
            )
            if first_q:
                questions.append(first_q)
        except Exception:
            questions.append("Tell me about your most recent role and responsibilities.")
        print(questions)
        session_id = str(uuid.uuid4())
        sessions[session_id] = {
            "q_index": 0,
            "questions": questions,
            "conversation": [],
            "job": job,
            "test_result_id": test_result_id,
            "resume_data": resume_data
        }

        test_result.status = "Started"
        test_result.started_at = datetime.utcnow()
        db.session.commit()
        print(session_id)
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
@swag_from("swagger_specs/get_question.yaml")
def get_question(session_id):
    if session_id not in sessions:
        return jsonify({"error": "Invalid or expired session"}), 404
    session = sessions[session_id]

    # get current index and questions
    QUESTIONS = session.get("questions", [])
    q_index = session.get("q_index", 0)
    print("getquestions" , QUESTIONS)
    # if out of range → interview finished
    if q_index >= len(QUESTIONS):
        return jsonify({
            "message": "Interview completed",
            "done": True
        }), 200

    question_text = QUESTIONS[q_index]
    try:
        audio_file = tts.generate_tts(question_text)
    except Exception as e:
        app.logger.exception("TTS ERROR")
        return jsonify({"error": "Failed to generate audio"}), 500

    # return audio file for current question
    return send_file(audio_file, mimetype="audio/mpeg")

@app.route("/submit_audio/<session_id>", methods=["POST"])
@auth_required("token")
@roles_required("applicant")
@swag_from("swagger_specs/submit_audio.yaml")
def submit_audio(session_id):
    try:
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
            os.remove(webm_path)
            return jsonify({"error": "Uploaded file is empty"}), 400

        try:
            candidate_text = speech_to_text.transcribe_audio(webm_path)
        except Exception:
            try:
                os.remove(webm_path)
            except:
                pass
            return jsonify({"error": "Failed to transcribe audio"}), 500
        finally:
            try:
                os.remove(webm_path)
            except:
                pass

        QUESTIONS = session.get("questions", [])
        q_index = session.get("q_index", 0)

        if q_index >= len(QUESTIONS):
            return jsonify({"error": "No active question to score"}), 400

        question_text = QUESTIONS[q_index]

        test_result = CandidateTestResult.query.get(session["test_result_id"])
        application = Application.query.get(test_result.application_id)
        job = JobPost.query.get(application.job_id)

        scoring = score_answer(
            answer=candidate_text,
            job_data=job.generated_jd,
            resume_data=application.resumeparsingdata.ai_output_structured
        )

        total_score = (
            scoring.get("skill", 0)
            + scoring.get("experience", 0)
            + scoring.get("communication", 0)
            + scoring.get("attitude", 0)
        )

        session["conversation"].append({
            "question_index": q_index,
            "question": question_text,
            "candidate_text": candidate_text,
            "timestamp": datetime.utcnow().isoformat(),
            "score": total_score,
            "breakdown": scoring,
        })

        session["job_data"] = job.generated_jd,
        session["resume_data"] = application.resumeparsingdata.ai_output_structured
        db.session.commit()

        session["q_index"] = q_index + 1

        ai_test = AiScreeningTest.query.get(test_result.test_id)
        if ai_test:
            calc = round(ai_test.duration_minutes / 2)
            max_questions = 3
        else:
            max_questions = 3

        next_question = False

        if len(session.get("questions", [])) < max_questions:
            try:
                next_q = generate_followup_question(
                    job_data=job.generated_jd,
                    resume_data=application.resumeparsingdata.ai_output_structured,
                    previous_question=question_text,
                    previous_answer=candidate_text,
                    scoring=scoring
                )
                if next_q and next_q.strip():
                    session["questions"].append(next_q.strip())
                    next_question = True
            except Exception:
                next_question = False

        if not next_question:
            save_final_screening_result(session)

        return jsonify({
            "message": "Answer processed successfully",
            "transcription": candidate_text,
            "next_question": next_question
        }), 200

    except Exception as e:
        print("SUBMIT_AUDIO ERROR:", e)
        return jsonify({"error": "Internal server error"}), 500



@app.route('/ping')
@auth_required("token")
def ping():
    return "Pong!"

@app.route('/test-db')
def test_db():
    try:
        db.session.execute(text('SELECT 1'))
        return "Database connection successful!"
    except Exception as e:
        return f"Database connection failed: {e}"

@app.route('/login/google')
@app.route('/login/google/<role>')
def google_login(role=None):
    allowed_roles = ["hr", "applicant", "support"]
    if role and role not in allowed_roles:
        return jsonify({"error": "Invalid role"}), 400
    if role:
        session["role"] = role
    session["auth_type"] = "login"
    redirect_uri = url_for('google_callback', _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route('/register/google/<role>')
def google_register(role):
    allowed_roles = ["hr", "applicant", "support"]
    if role not in allowed_roles:
        return jsonify({"error": "Invalid role"}), 400
    session["role"] = role
    session["auth_type"] = "register"
    redirect_uri = url_for('google_callback', _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route('/auth/google/callback')
def get_google_auth_data():
    """Retrieve stored OAuth auth data using callback token (single-use)"""
    token = request.args.get('token')
    if not token:
        return jsonify({"error": "No callback token provided"}), 400

    auth_data = oauth_callback_store.pop(token, None)
    if not auth_data:
        return jsonify({"error": "Callback token not found or expired"}), 401

    if datetime.utcnow() > auth_data.get("expires_at"):
        return jsonify({"error": "Callback token expired"}), 401

    return jsonify({
        "token": auth_data["token"],
        "user": auth_data["user"],
        "is_new_user": auth_data.get("is_new_user", False),
        "auth_type": auth_data.get("auth_type", "login")
    }), 200

@app.route('/login/google/authorized')
def google_callback():
    try:
        token = google.authorize_access_token()
        user_info = google.userinfo()
        auth_type = session.pop("auth_type", "login")
        role_name = session.pop("role", None)

        user = User.query.filter_by(email=user_info["email"]).first()
        is_new_user = user is None

        if not user:
            # For registration: use provided role or default to "applicant"
            if not role_name:
                role_name = "applicant"
            user = app.security.datastore.create_user(
                    email=user_info["email"],
                    name=user_info.get("name"),
                    google_id=user_info["sub"],
                    password=hash_password("google-oauth"),
                    active=True,
                )
            role = Role.query.filter_by(name=role_name).first()
            if role:
                user.roles.append(role)
        # For login: use existing user's role, ignore role_name from session

        db.session.add(user)
        db.session.commit()
        login_user(user)
        auth_token = user.get_auth_token()

        # Store auth data with a token for frontend to retrieve
        callback_token = str(uuid.uuid4())
        oauth_callback_store[callback_token] = {
            "token": auth_token,
            "user": {
                "id": str(user.id),
                "name": user.name,
                "email": user.email,
                "roles": [r.name for r in user.roles]
            },
            "is_new_user": is_new_user,
            "auth_type": auth_type,
            "expires_at": datetime.utcnow() + timedelta(minutes=5)
        }

        # Redirect to frontend callback handler with token
        frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
        return redirect(f"{frontend_url}/auth-callback?token={callback_token}")
    except Exception as e:
        print("GOOGLE_CALLBACK ERROR:", e)
        auth_type = session.pop("auth_type", "login")
        frontend_url = os.getenv("FRONTEND_URL", "http://localhost:5173")
        return redirect(f"{frontend_url}/login?error=google_auth_failed")

@app.route("/api/login", methods=["POST"])
@swag_from("swagger_specs/login.yaml")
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
@swag_from("swagger_specs/register.yaml")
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

@app.route('/api/autofill-form', methods=['POST'])
@swag_from("swagger_specs/autofill-form.yaml")
def autofill_form():
    """Autofill a form using AI from uploaded PDF resume."""
    try:
        # Check if file is present in request
        if 'file' not in request.files:
            return jsonify({"error": "No file part in the request"}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No selected file"}), 400

        # Validate file extension
        filename = secure_filename(file.filename)
        ext = os.path.splitext(filename)[1].lower()
        if ext != '.pdf':
            return jsonify({"error": "Only PDF files are allowed"}), 400

        # Read file content
        pdf_content = file.read()
        if not pdf_content:
            return jsonify({"error": "File is empty"}), 400

        # Process with AutofillFormService
        service = AutofillFormService()
        result = service.autofill_form(pdf_content)

        if not result.get("success"):
            error_msg = result.get("error", "Failed to autofill form")
            logger.error(f"[autofill_form] Extraction failed: {error_msg}")
            return jsonify({"error": error_msg}), 500

        form_data = result.get("form_data") or {}

        # Log full extracted data
        logger.info("[autofill_form] ✓ Extraction successful")
        logger.info(f"[autofill_form] Full form_data: {form_data}")

        # Only return data; saving to Profile happens on a separate endpoint
        return jsonify({
            "message": "Form autofilled successfully",
            "form_data": form_data,
        }), 200

    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        return jsonify({"error": f"Failed to autofill form: {str(e)}"}), 500


@app.route('/api/profile/<user_id>', methods=['GET'])
def get_profile(user_id):
    """
    Retrieve a user's Profile data.

    Returns:
    {
      "profile": {
        "id": "...",
        "user_id": "...",
        "personal_info": {...},
        "education": [...],
        "skills": [...],
        "professional_experience": [...],
        "projects": [...],
        "achievements": [...],
        "professional_summary": "..."
      }
    }
    """
    logger.info(f"[GET /api/profile] Request started | user_id={user_id}")

    try:
        try:
            user_uuid = uuid.UUID(user_id)
            logger.debug(f"[GET /api/profile] UUID conversion successful | user_uuid={user_uuid}")
        except (ValueError, TypeError) as e:
            logger.warning(f"[GET /api/profile] Invalid UUID format | user_id={user_id} | error={str(e)}")
            return jsonify({"error": "Invalid user_id format, must be a UUID."}), 400

        from .models import Profile  # local import to avoid circular issues

        logger.debug(f"[GET /api/profile] Querying database | user_uuid={user_uuid}")
        profile = Profile.query.filter_by(user_id=user_uuid).first()

        if not profile:
            logger.warning(f"[GET /api/profile] Profile not found in database | user_uuid={user_uuid}")
            return jsonify({"error": "Profile not found"}), 404

        logger.info(f"[GET /api/profile] Profile found | profile_id={profile.id} | user_uuid={user_uuid}")
        logger.debug(f"[GET /api/profile] Profile data | personal_info={profile.personal_info} | skills_count={len(profile.skills) if profile.skills else 0}")

        response_data = {
            "profile": {
                "id": str(profile.id),
                "user_id": str(profile.user_id),
                "personal_info": profile.personal_info,
                "education": profile.education,
                "skills": profile.skills,
                "professional_experience": profile.professional_experience,
                "projects": profile.projects,
                "achievements": profile.achievements,
                "professional_summary": profile.professional_summary,
                "resume_storage_path": profile.resume_storage_path,
            }
        }

        logger.info(f"[GET /api/profile] Success | user_uuid={user_uuid} | profile_id={profile.id}")
        return jsonify(response_data), 200

    except Exception as e:
        logger.error(f"[GET /api/profile] Unexpected error | user_id={user_id} | error={str(e)} | traceback={traceback.format_exc()}")
        return jsonify({"error": f"Failed to retrieve profile: {str(e)}"}), 500


def parse_education_string(edu_string: str) -> dict:
    """Converts a flattened education string to a structured dictionary."""
    if not edu_string:
        return {}

    parts = [p.strip() for p in edu_string.split(',')]

    year = parts[-1] if parts else None
    institution = parts[-2].strip() if len(parts) > 1 else None
    program = ", ".join(parts[:-2]).strip() if len(parts) > 2 else parts[0]

    return {
        "institution": institution,
        "program": program,
        "year": year
    }

def parse_experience_string(exp_string: str) -> dict:
    """Converts a flattened experience string to a structured dictionary."""
    if not exp_string:
        return {}

    parts = [p.strip() for p in exp_string.split('|', 2)]

    header = parts[0] if len(parts) > 0 else ""
    dates = parts[1] if len(parts) > 1 else ""
    summary = parts[2] if len(parts) > 2 else ""

    # Extract Title and Organization from header (Format: "Title, Company")
    header_parts = [p.strip() for p in header.split(',', 1)]
    title = header_parts[0] if len(header_parts) > 0 else None
    organization = header_parts[1] if len(header_parts) > 1 else None

    # Extract dates (Format: "Start Date - End Date")
    start_date = dates.split(' - ')[0].strip() if ' - ' in dates else dates.strip()
    end_date = dates.split(' - ')[-1].strip() if ' - ' in dates and len(dates.split(' - ')) > 1 else 'Present'

    return {
        "title": title,
        "organization": organization,
        "start_date": start_date,
        "end_date": end_date,
        "summary": summary
    }

@app.route('/api/profile/<user_id>', methods=['POST'])
@swag_from("swagger_specs/profile-save.yaml")
def save_profile(user_id):
    """
    Save (create or update) a user's Profile from form/structured data,
    transforming flat string lists back into structured dictionaries for persistence.
    """
    logger.info(f"[POST /api/profile] Request started | user_id={user_id}")

    try:
        try:
            user_uuid = uuid.UUID(user_id)
        except (ValueError, TypeError) as e:
            logger.warning(f"[POST /api/profile] Invalid UUID format | error={str(e)}")
            return jsonify({"error": "Invalid user_id format, must be a UUID."}), 400

        payload = request.get_json(silent=True) or {}
        print(f"Payload: {payload}")
        structured = payload.get("structured_data") or payload

        raw_education = structured.get("education", [])
        if raw_education and isinstance(raw_education, list) and isinstance(raw_education[0], str):
            structured["education"] = [parse_education_string(e) for e in raw_education if e and e.strip()]

        # 2. Transform Professional Experience
        raw_experience = structured.get("professional_experience", [])
        if raw_experience and isinstance(raw_experience, list) and isinstance(raw_experience[0], str):
            structured["professional_experience"] = [parse_experience_string(e) for e in raw_experience if e and e.strip()]

        personal_info = structured.get("personal_info", {})

        logger.debug(f"[POST /api/profile] Querying for existing profile | user_uuid={user_uuid}")
        profile = Profile.query.filter_by(user_id=user_uuid).first()

        if profile is None:
            logger.info(f"[POST /api/profile] Creating new profile | user_uuid={user_uuid}")
            profile = Profile(
                user_id=user_uuid,
                personal_info=structured.get("personal_info"),
                education=structured.get("education"),
                skills=structured.get("skills"),
                professional_experience=structured.get("professional_experience"),
                projects=structured.get("projects"),
                achievements=structured.get("achievements"),
                professional_summary=structured.get("professional_summary"),
            )
            db.session.add(profile)
        else:
            logger.info(f"[POST /api/profile] Updating existing profile | user_uuid={user_uuid} | profile_id={profile.id}")
            profile.personal_info = structured.get("personal_info")
            profile.education = structured.get("education")
            profile.skills = structured.get("skills")
            profile.professional_experience = structured.get("professional_experience")
            profile.projects = structured.get("projects")
            if "achievements" in structured:
                profile.achievements = structured.get("achievements")
            if "professional_summary" in structured:
                profile.professional_summary = structured.get("professional_summary")

        db.session.commit()
        logger.info(f"[POST /api/profile] Database commit successful | user_uuid={user_uuid} | profile_id={profile.id}")

        return jsonify({
            "message": "Profile saved successfully",
            "profile": {
                "id": str(profile.id),
                "user_id": str(profile.user_id),
            },
        }), 200

    except Exception as e:
        logger.error(f"[POST /api/profile] Exception occurred | user_id={user_id} | error={str(e)} | traceback={traceback.format_exc()}")
        db.session.rollback()
        logger.debug(f"[POST /api/profile] Database rollback completed")
        return jsonify({"error": f"Failed to save profile: {str(e)}"}), 500

@app.route('/api/resumes/analyze', methods=['POST'])
@swag_from("swagger_specs/resumes-analyze.yaml")
# @auth_required()
def analyze_resume():
    """
    Analyze a candidate's stored profile JSON for a specific job using Gemini.

    Expected JSON body:
    {
      "user_id": "<applicant UUID>",
      "job_id": "<job UUID>"
    }

    This endpoint will:
    - Load the Profile for the given user_id.
    - Load the JobPost for the given job_id.
    - Create a new Application row linking the user and job.
    - Run Gemini-based analysis using the stored profile JSON.
    - Persist results into ResumeParsingData and return application_id and job_id.
    """
    try:
        payload = request.get_json(silent=True) or {}
        user_id_str = payload.get("user_id")
        job_id_str = payload.get("job_id")

        if not user_id_str or not job_id_str:
            return jsonify({"error": "Both 'user_id' and 'job_id' are required"}), 400

        try:
            user_uuid = uuid.UUID(user_id_str)
            job_uuid = uuid.UUID(job_id_str)
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid UUID format for user_id or job_id"}), 400

        profile = Profile.query.filter_by(user_id=user_uuid).first()
        if not profile:
            return jsonify({"error": "Profile not found for applicant"}), 404

        job_post = JobPost.query.get(job_uuid)
        if not job_post:
            return jsonify({"error": "Job post not found"}), 404

        application = Application.query.filter_by(
            applicant_id=user_uuid,
            job_id=job_post.id
        ).first()

        if not application:
            application = Application(
                applicant_id=user_uuid,
                job_id=job_post.id,
            )
        db.session.add(application)
        db.session.commit()

        service = ResumeParserService()
        result = service.process_application(str(application.id))

        if not result.get("success"):
            status = result.get("status", 400)
            return jsonify({"error": result.get("error", "Failed to analyze resume")}), status

        return jsonify({
            "message": "Profile analyzed successfully",
            "application_id": result.get("application_id"),
            "job_id": result.get("job_id"),
            "profile_id": str(profile.id),
            "ai_output_structured": result.get("ai_output_structured"),
        }), 200
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Failed to analyze resume: {str(e)}"}), 500


@app.route('/api/resume', methods=['POST'])
@swag_from("swagger_specs/applications-resume-upload.yaml")
# @auth_required()
def upload_resume():
    """Upload a resume file using Supabase helper and store the generated URL on the application."""
    try:

        profile = Profile.query.filter_by(user_id=current_user.id).first()
        if not profile:
            return jsonify({"error": "Profile not found for applicant"}), 404

        if 'file' not in request.files:
            return jsonify({"error": "No file part in the request"}), 400
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No selected file"}), 400

        filename = secure_filename(file.filename)
        ext = os.path.splitext(filename)[1].lower()
        if ext != '.pdf':
            return jsonify({"error": "Only PDF files are allowed"}), 400

        upload_result = upload_resume_file(
            applicant_id=current_user.id,
            file_data=file.read(),
            file_name=filename
        )
        if not upload_result.get("success"):
            return jsonify({"error": "Upload to Supabase failed", "details": upload_result.get("error")}), 502

        storage_path = upload_result["storage_path"]
        signed_url = get_signed_resume_url(storage_path, expiry_seconds=24 * 60 * 60)
        if not signed_url:
            return jsonify({"error": "Failed to generate resume URL"}), 502

        profile.resume_storage_path = storage_path
        db.session.commit()

        return jsonify({
            "message": "Resume uploaded successfully",
            "profile_id": str(profile.id),
            "resume_file_url": signed_url
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Failed to upload resume: {str(e)}"}), 500


@app.route('/api/resume/<user_id>', methods=['GET'])
@auth_required()
def get_resume_url(user_id):
    """Get a signed URL for viewing the user's resume."""
    try:
        try:
            user_uuid = uuid.UUID(user_id)
        except (ValueError, TypeError):
            return jsonify({"error": "Invalid user_id format"}), 400

        profile = Profile.query.filter_by(user_id=user_uuid).first()
        if not profile or not profile.resume_storage_path:
            return jsonify({"error": "Resume not found"}), 404

        signed_url = get_signed_resume_url(profile.resume_storage_path, expiry_seconds=24 * 60 * 60)
        if not signed_url:
            return jsonify({"error": "Failed to generate resume URL"}), 502

        return jsonify({
            "signed_url": signed_url,
            "storage_path": profile.resume_storage_path
        }), 200

    except Exception as e:
        return jsonify({"error": f"Failed to get resume URL: {str(e)}"}), 500


@app.route('/api/applications', methods=['POST'])
@swag_from("swagger_specs/applications-create.yaml")
# @auth_required()
def create_application():
    """Create a new application. Used for testing upload_resume and analyze_resume routes."""
    try:
        data = request.get_json() or {}

        if 'job_id' not in data:
            return jsonify({"error": "job_id is required"}), 400
        if 'applicant_id' not in data:
            return jsonify({"error": "applicant_id is required"}), 400

        job_id = data['job_id']
        applicant_id = data['applicant_id']

        job_post = JobPost.query.get(job_id)
        if not job_post:
            return jsonify({"error": "Job post not found"}), 404

        user = User.query.get(applicant_id)
        if not user:
            return jsonify({"error": "User not found"}), 404

        existing_application = Application.query.filter_by(
            job_id=job_id,
            applicant_id=applicant_id
        ).first()

        if existing_application:
            return jsonify({
                "error": "This applicant has already applied to this job.",
                "application_id": str(existing_application.id)
            }), 409

        # 4. Create application
        application = Application(
            job_id=job_id,
            applicant_id=applicant_id,
            status=data.get('status', 'Applied')
        )

        db.session.add(application)
        db.session.commit()

        return jsonify({
            "message": "Application created successfully",
            "application_id": str(application.id),
            "job_id": str(application.job_id),
            "applicant_id": str(application.applicant_id),
            "status": application.status
        }), 201

    except IntegrityError as e:
        db.session.rollback()
        return jsonify({"error": "Application already exists (Concurrency Conflict)."}), 409

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Failed to create application: {str(e)}"}), 500


@app.route('/api/job-descriptions/generate', methods=['POST'])
@swag_from("swagger_specs/job-descriptions-generate.yaml")
@auth_required()
def generate_job_description():
    """Generate a job description using AI and save as Draft."""
    try:
        data = request.get_json() or {}
        required_fields = ["title", "description"]
        missing = [f for f in required_fields if not data.get(f)]
        if missing:
            return jsonify({
                'error': f"Missing required fields: {', '.join(missing)}"
            }), 400

        job_title = data['title']

        existing_post = JobPost.query.filter_by(title=job_title).first()
        if existing_post:
            return jsonify({
                'error': f"A job post with the title '{job_title}' already exists.",
                'job_post_id': str(existing_post.id)
            }), 409 # 409 Conflict

        # Generate JD using JDGeneratorService
        generator = JDGeneratorService()
        jd_text = generator.generate(data)

        # Create and save JobPost as Draft
        job_post = JobPost(
            title=data['title'],
            description=data['description'],
            department=data.get('department'),
            location=data.get('location'),
            employment_type=data.get('employment_type'),
            experience_years=data.get('experience_years'),
            salary_range=data.get('salary_range'),
            education_level=data.get('education_level'),
            responsibilities=data.get('responsibilities'),
            required_skills=data.get('required_skills'),
            benefits=data.get('benefits'),
            keywords=data.get('keywords'),
            generated_jd=jd_text,
            hr_manager_id=current_user.id,
            status='Draft'
        )

        db.session.add(job_post)
        db.session.commit()

        return jsonify({
            'message': 'Job description generated and saved as draft',
            'job_description': {
                'id': str(job_post.id),
                'title': job_post.title,
                'description': job_post.description,
                'department': job_post.department,
                'location': job_post.location,
                'employment_type': job_post.employment_type,
                'experience_years': job_post.experience_years,
                'salary_range': job_post.salary_range,
                'education_level': job_post.education_level,
                'responsibilities': job_post.responsibilities,
                'required_skills': job_post.required_skills,
                'benefits': job_post.benefits,
                'keywords': job_post.keywords,
                'generated_jd': job_post.generated_jd,
                'status': job_post.status,
                'created_at': job_post.created_at.isoformat(),
                'hr_manager_id': str(job_post.hr_manager_id)
            }
        }), 201

    except IntegrityError as ie:
        db.session.rollback()
        # This catches the race condition where another process created the title
        # after the check but before this commit.
        return jsonify({
            'error': f"A job post with the title '{job_title}' already exists (Concurrency Conflict)."
        }), 409

    except ValueError as ve:
        return jsonify({'error': str(ve)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to generate job description: {str(e)}'}), 500

@app.route('/api/job-descriptions', methods=['GET'])
@swag_from("swagger_specs/job-descriptions-list.yaml")
def list_job_descriptions():
    """
    List job descriptions.
    - Without authentication: Returns all published jobs
    - With ?mine=true: Returns authenticated user's jobs (drafts + published)
    """
    try:
        mine = request.args.get('mine', 'false').lower() == 'true'
        status = request.args.get('status')  # Optional: filter by Draft or Published

        if mine:
            # User must be authenticated to view their own jobs
            if not hasattr(current_user, 'id'):
                return jsonify({'error': 'Authentication required'}), 401

            query = JobPost.query.filter_by(hr_manager_id=current_user.id)\
                                 .order_by(JobPost.created_at.desc())

            if status:
                query = query.filter_by(status=status)

            job_posts = query.all()

            return jsonify({
                'job_descriptions': [{
                    'id': str(jp.id),
                    'title': jp.title,
                    'description': jp.description,
                    'status': jp.status,
                    'employment_type': jp.employment_type,
                    'created_at': jp.created_at.isoformat(),
                    'location': jp.location,
                    'salary_range': jp.salary_range,
                    'department': jp.department,
                    'generated_jd': jp.generated_jd
                } for jp in job_posts]
            }), 200
        else:
            # Public: return only published jobs
            job_posts = JobPost.query.filter_by(status='Published')\
                                    .order_by(JobPost.created_at.desc())\
                                    .all()

            return jsonify({
                'job_descriptions': [{
                    'id': str(jp.id),
                    'title': jp.title,
                    'description': jp.description,
                    'status': jp.status,
                    'employment_type': jp.employment_type,
                    'created_at': jp.created_at.isoformat(),
                    'location': jp.location,
                    'salary_range': jp.salary_range,
                    'hr_manager_id': str(jp.hr_manager_id),
                    'generated_jd': jp.generated_jd
                } for jp in job_posts]
            }), 200

    except Exception as e:
        return jsonify({'error': f'Failed to retrieve job descriptions: {str(e)}'}), 500


@app.route('/api/job-descriptions/<job_description_id>', methods=['GET'])
@swag_from("swagger_specs/job-descriptions-get.yaml")
def get_job_description(job_description_id):
    """Get a specific job description."""
    try:
        job_post = JobPost.query.get(job_description_id)
        if not job_post:
            return jsonify({'error': 'Job post not found'}), 404

        return jsonify({
            'job_description': {
                'id': str(job_post.id),
                'title': job_post.title,
                'description': job_post.description,
                'department': job_post.department,
                'location': job_post.location,
                'employment_type': job_post.employment_type,
                'experience_years': job_post.experience_years,
                'salary_range': job_post.salary_range,
                'education_level': job_post.education_level,
                'responsibilities': job_post.responsibilities,
                'required_skills': job_post.required_skills,
                'company_overview': job_post.company_overview,
                'benefits': job_post.benefits,
                'keywords': job_post.keywords,
                'generated_jd': job_post.generated_jd,
                'status': job_post.status,
                'created_at': job_post.created_at.isoformat(),
                'hr_manager_id': str(job_post.hr_manager_id)
            }
        }), 200

    except Exception as e:
        return jsonify({'error': f'Failed to retrieve job description: {str(e)}'}), 500


@app.route('/api/job-descriptions/<job_description_id>', methods=['PUT'])
@auth_required()
@swag_from("swagger_specs/job-descriptions-update.yaml")
def update_job_description(job_description_id):
    """Update a job description. Allows editing all fields including regenerating the description."""
    try:
        job_post = JobPost.query.get(job_description_id)
        if not job_post:
            return jsonify({'error': 'Job post not found'}), 404

        # Check if user has permission to edit (only creator can edit)
        if job_post.hr_manager_id != current_user.id:
            return jsonify({'error': 'Permission denied. You can only edit your own job posts.'}), 403

        data = request.get_json() or {}

        # Allowed fields that can be updated
        updatable_fields = [
            'title', 'description', 'department', 'location',
            'employment_type', 'experience_years', 'salary_range',
            'education_level', 'responsibilities', 'required_skills',
            'company_overview', 'benefits', 'keywords', 'status', 'generated_jd'
        ]

        # Update fields if provided
        for field in updatable_fields:
            if field in data:
                setattr(job_post, field, data[field])

        # Only regenerate JD if generated_jd is NOT provided (i.e., user edited other fields)
        if 'generated_jd' not in data:
            generator = JDGeneratorService()
            params = {
                'title': job_post.title,
                'description': job_post.description,
                'department': job_post.department,
                'location': job_post.location,
                'employment_type': job_post.employment_type,
                'experience_years': job_post.experience_years,
                'salary_range': job_post.salary_range,
                'responsibilities': job_post.responsibilities,
                'required_skills': job_post.required_skills,
                'benefits': job_post.benefits,
                'keywords': job_post.keywords,
            }
            job_post.generated_jd = generator.generate(params)

        db.session.commit()

        return jsonify({
            'message': 'Job description updated successfully',
            'job_description': {
                'id': str(job_post.id),
                'title': job_post.title,
                'description': job_post.description,
                'department': job_post.department,
                'location': job_post.location,
                'employment_type': job_post.employment_type,
                'experience_years': job_post.experience_years,
                'salary_range': job_post.salary_range,
                'education_level': job_post.education_level,
                'responsibilities': job_post.responsibilities,
                'required_skills': job_post.required_skills,
                'company_overview': job_post.company_overview,
                'benefits': job_post.benefits,
                'keywords': job_post.keywords,
                'generated_jd': job_post.generated_jd,
                'status': job_post.status,
                'created_at': job_post.created_at.isoformat(),
                'hr_manager_id': str(job_post.hr_manager_id)
            }
        }), 200

    except ValueError as ve:
        db.session.rollback()
        return jsonify({'error': str(ve)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update job description: {str(e)}'}), 500


@app.route('/api/job-descriptions/<job_description_id>', methods=['DELETE'])
@auth_required()
@swag_from("swagger_specs/job-descriptions-delete.yaml")
def delete_job_description(job_description_id):
    """Delete a job description. Only the creator can delete their own job descriptions."""
    try:
        job_post = JobPost.query.get(job_description_id)
        if not job_post:
            return jsonify({'error': 'Job post not found'}), 404

        # Check if user has permission to delete (only creator can delete)
        if job_post.hr_manager_id != current_user.id:
            return jsonify({'error': 'Permission denied. You can only delete your own job posts.'}), 403

        # Store title for response message
        title = job_post.title

        # Delete the job post
        db.session.delete(job_post)
        db.session.commit()

        return jsonify({
            'message': f'Job description "{title}" deleted successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to delete job description: {str(e)}'}), 500

@app.route("/create_ai_screening_test", methods=["POST"])
@auth_required("token")
@roles_required("hr")
def create_ai_screening_test():
    try:
        payload = request.json or {}
        application_id = payload.get("application_id")

        if not application_id:
            return jsonify({"error": "application_id is required"}), 400
        application = Application.query.get(application_id)
        if not application:
            return jsonify({"error": "Application not found"}), 404
        job_post = application.job_post
        if not job_post:
            return jsonify({"error": "Job post not found"}), 404
        ai_test_obj = AiScreeningTest.query.filter_by(job_post_id=job_post.id).first()
        if not ai_test_obj:
            ai_test_obj = AiScreeningTest(
                name=f"AI Screening for {job_post.title}",
                description=f"Automated AI interview for the role of {job_post.title}",
                duration_minutes=5,
                job_post_id=job_post.id
            )
            db.session.add(ai_test_obj)
            db.session.commit()

        existing_test = CandidateTestResult.query.filter_by(application_id=application_id).first()
        if existing_test:
            return jsonify({
                "message": "Test already exists for this application",
                "test_result_id": str(existing_test.id),
                "test_id": str(existing_test.test_id)
            }), 200
        expiry = datetime.utcnow() + timedelta(hours=24*7)

        test_result = CandidateTestResult(
            id=uuid.uuid4(),
            application_id=application_id,
            test_id=ai_test_obj.id,
            status="Scheduled",
            expiry_date=expiry,
            scheduled_at=datetime.utcnow()
        )

        db.session.add(test_result)
        db.session.commit()

        return jsonify({
            "message": "AI Screening Test Created",
            "test_result_id": str(test_result.id),
            "test_id": str(ai_test_obj.id),
            "expires_at": expiry.isoformat()
        }), 200

    except Exception as e:
        print("CREATE_AI_TEST ERROR:", e)
        db.session.rollback()
        return jsonify({"error": "Internal server error"}), 500


@app.route("/conversation/<test_result_id>", methods=["GET"])
@auth_required("token")
@roles_required("hr")
def get_conversation(test_result_id):
    try:
        result = CandidateTestResult.query.get(test_result_id)
        if not result:
            return jsonify({"error": "Interview result not found"}), 404
        conversation = result.conversation or []

        formatted = [
            {
                "question": item.get("question", ""),
                "answer": item.get("answer", "")
            }
            for item in conversation
        ]

        return jsonify({
            "test_result_id": str(result.id),
            "conversation": formatted
        }), 200

    except Exception as e:
        print("GET_CONVERSATION_JSON ERROR:", e)
        return jsonify({"error": "Internal server error"}), 500

@app.route("/interview-summary/<job_post_id>", methods=["GET"])
@auth_required("token")
@roles_required("hr")
def get_interview_summary(job_post_id):
    try:
        job = JobPost.query.get(job_post_id)

        if not job:
            return jsonify({"error": "Job post not found"}), 404

        response_list = []

        for application in job.applications:
            candidate = application.applicant

            result = CandidateTestResult.query.filter_by(application_id=application.id).first()
            if not result or not result.ai_screening_data:
                continue

            ai_data = result.ai_screening_data

            strengths = ai_data.get("strengths", "")
            if isinstance(strengths, list):
                strengths = ", ".join(strengths)
            elif strengths is None:
                strengths = ""

            feedback = ai_data.get("ai_feedback", "")
            if isinstance(feedback, list):
                feedback = " ".join(feedback)
            elif feedback is None:
                feedback = ""

            response_list.append({
                "id": str(application.id),
                "name": candidate.name,
                "match": result.ai_screening_data.get("final_score", ""),
                "strengths": strengths,
                "feedback": feedback
            })

        return jsonify(response_list), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/job/<uuid:job_id>/create-ai-screening-tests", methods=["POST"])
@auth_required("token")
@roles_required("hr")
def bulk_create_ai_screening_tests(job_id):
    try:
        payload = request.json or {}
        min_score = payload.get("min_score", 0)
        date_str = payload.get("date")
        time_str = payload.get("time")

        if not date_str or not time_str:
            return jsonify({"error": "date and time are required"}), 400

        try:
            scheduled_datetime = datetime.strptime(
            f"{date_str} {time_str}",
            "%Y-%m-%d %H:%M"
            )
        except ValueError:
            return jsonify({"error": "Invalid date or time format. Use yyyy-mm-dd and HH:MM"}), 400

        job_post = JobPost.query.get(job_id)
        if not job_post:
            return jsonify({"error": "Job post not found"}), 404


        ai_test = AiScreeningTest.query.filter_by(job_post_id=job_id).first()
        if not ai_test:
            ai_test = AiScreeningTest(
                id=uuid.uuid4(),
                name=f"AI Screening for {job_post.title}",
                description=f"AI interview for {job_post.title}",
                duration_minutes=5,
                job_post_id=job_id
            )
            db.session.add(ai_test)
            db.session.commit()

        assigned_candidates = []


        for application in job_post.applications:

            resume_data = application.resumeparsingdata
            if not resume_data:
                # application.status = "Rejected"
                continue

            ai_struct = resume_data.ai_output_structured or {}
            assessment = ai_struct.get("ai_assessment", {})
            resume_score = assessment.get("overall_fit_score")

            if resume_score is None or resume_score < min_score:
                # application.status = "Rejected"
                continue

            existing = CandidateTestResult.query.filter_by(
                application_id=application.id
            ).first()
            if existing:
                application.status = "ScreeningScheduled"
                continue


            expiry = scheduled_datetime + timedelta(days=7)

            test_result = CandidateTestResult(
                id=uuid.uuid4(),
                application_id=application.id,
                test_id=ai_test.id,
                status="Scheduled",
                scheduled_at=scheduled_datetime,
                expiry_date=expiry
            )
        
            db.session.add(test_result)
            application.status = "ScreeningScheduled"
            assigned_candidates.append({
                "application_id": str(application.id),
                "candidate_name": application.applicant.name,
                "resume_score": resume_score,
                "email": application.applicant.email,
                "scheduled_at": scheduled_datetime.isoformat(),
                "expiry_date": expiry.isoformat(),
                "test_result_id": str(test_result.id)
            })

        db.session.commit()

        return jsonify({
            "message": "AI Screening Tests created for qualified candidates",
            "ai_test_id": str(ai_test.id),
            "count": len(assigned_candidates),
            "assigned_candidates": assigned_candidates
        }), 200

    except Exception as e:
        db.session.rollback()
        print("ERROR IN BULK CREATE:", e)
        return jsonify({"error": "Internal server error"}), 500


@app.route("/api/job-posts/<job_post_id>/candidates", methods=["GET"])
@auth_required("token")
def get_candidates_for_job(job_post_id):
    applications = (
    Application.query
    .filter_by(job_id=job_post_id)
    .join(Application.applicant)
    .outerjoin(ResumeParsingData)
    .all()
    )

    candidates_list = []
    for application in applications:
        parsed = application.resumeparsingdata.ai_output_structured if application.resumeparsingdata else None
        skills = None
        if parsed:
            raw_skills = parsed["structured_data"].get("skills")
            if isinstance(raw_skills, list):
                if raw_skills and isinstance(raw_skills[0], dict):
                    skills = [s.get("name") for s in raw_skills]
                else:
                    skills = raw_skills

        candidates_list.append({
            "id": str(application.applicant.id),
            "name": application.applicant.name,
            "linkedin": parsed["structured_data"]["contact_info"].get("linkedin_url") if parsed else None,
            "match": int(application.ai_score * 100) if application.ai_score else None,
            "email": application.applicant.email,
            "experience": parsed["extraction_summary"]["total_experience_years"] if parsed else None,
            "location": (
                parsed["extraction_summary"].get("preferred_location")
                if parsed and parsed["extraction_summary"].get("preferred_location")
                else None
            ),
            "appliedDate": application.application_date.date().isoformat() if application.application_date else None,
            "skills": skills
        })

    return jsonify(candidates_list), 200


@app.route("/interviews/<job_id>", methods=["GET"])
@auth_required("token")
def get_interviews_for_job(job_id):
    """Get interviews for a specific job post scheduled by the HR manager using HR agent."""
    try:
        job_uuid = uuid.UUID(job_id)
    except:
        return jsonify({"error": "Invalid job_id"}), 400
    job = JobPost.query.filter_by(id=job_uuid, hr_manager_id=current_user.id).first()
    if not job:
        return jsonify({"error": "Job not found or unauthorized"}), 404
    interviews = InterviewSchedule.query.filter_by(job_post_id=job_uuid)\
        .order_by(InterviewSchedule.start_time.desc())\
        .all()
    print(interviews)
    result = []
    for interview in interviews:

        applicant = interview.application.applicant

        result.append({
            "interview_id": str(interview.id),
            "application_id": str(interview.application_id),
            "applicant_name": applicant.name if applicant else None,
            "applicant_email": applicant.email if applicant else None,
            "google_event_title": interview.google_event_title,
            "google_event_description": interview.google_event_description,
            "start_time": interview.start_time.isoformat(),
            "end_time": interview.end_time.isoformat(),
            "status": interview.status,
            "meet_link": interview.meet_link,
            "duration_minutes": interview.duration_minutes
        })

    return jsonify(result), 200



@app.route("/applicant/applications", methods=["GET"])
@auth_required("token")
def get_applicant_applications():
    """Get all applications for the logged-in applicant."""
    try:
        applicant_id = current_user.id

        applications = (
            Application.query
            .filter_by(applicant_id=applicant_id)
            .order_by(Application.application_date.desc())
            .all()
        )
    
        results = []
        for application in applications:
            job = application.job_post

            candidate_test_result = None
            test_result_data = None
            if application.status == "ScreeningScheduled":
                candidate_test_result = CandidateTestResult.query.filter_by(
                    application_id=application.id
                ).one_or_none()

                if candidate_test_result:
                    test_result_data = {
                        "test_result_id": str(candidate_test_result.id),
                        "test_status": candidate_test_result.status,
                        "scheduled_at": candidate_test_result.scheduled_at.isoformat() if candidate_test_result.scheduled_at else None,
                        "expiry_date": candidate_test_result.expiry_date.isoformat() if candidate_test_result.expiry_date else None,
                    }

            results.append({
                "application_id": str(application.id),
                "job_id": str(job.id) if job else None,
                "job_title": job.title if job else None,
                "job_location": job.location if job else None,
                "status": application.status,
                "applied_on": application.application_date.isoformat(),
                "ai_score": application.ai_score,
                "test_details": test_result_data
            })

        return jsonify({
            "count": len(results),
            "applications": results
        }), 200


    except Exception as e:
        return jsonify({"error": str(e)}), 500
