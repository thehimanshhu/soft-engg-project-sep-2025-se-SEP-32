from flask import current_app as app, url_for, request, session, jsonify, send_file, redirect
from flask_security import auth_required, current_user, roles_required
from sqlalchemy import text
from werkzeug.utils import secure_filename
import os
import uuid
from datetime import datetime, timedelta
from .models import db, Application, JobPost, ResumeParsingData, User, Role, AiScreeningTest, CandidateTestResult

# Temporary storage for OAuth callback data (expires after 5 minutes)
oauth_callback_store = {}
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

        ai_test = AiScreeningTest.query.get(test_result.test_id)

        if not ai_test:
            return jsonify({"error": "AI screening test not found"}), 404

        job = JobPost.query.get(ai_test.job_post_id)
        if not job:
            return jsonify({"error": "Job post not found"}), 404

        session_id = str(uuid.uuid4())
        sessions[session_id] = {
            "q_index": 0,
            "questions": QUESTIONS,
            "conversation": [],
            "job": job,
            "test_result_id": test_result_id
        }

        test_result.status = "Started"
        test_result.started_at = datetime.utcnow()
        db.session.commit()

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
@swag_from("swagger_specs/submit_audio.yaml")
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

    job = session["job"]
    questions = session["questions"]

    if not next_question:
        result = CandidateTestResult.query.get(session["test_result_id"])
        result.conversation = session["conversation"]
        result.ai_screening_data = {
        "completed_at": datetime.utcnow().isoformat(),
        "conversation": session["conversation"]
        }
        result.completed_at = datetime.utcnow()
        result.status = "Completed"

        db.session.commit()

    return jsonify({
        "message": "Answer processed successfully",
        "transcription": candidate_text,
        "next_question": next_question
    }), 200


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
            return jsonify({"error": error_msg}), 500

        return jsonify({
            "message": "Form autofilled successfully",
            "form_data": result.get("form_data")
        }), 200

    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        return jsonify({"error": f"Failed to autofill form: {str(e)}"}), 500

@app.route('/api/resumes/<application_id>/analyze', methods=['POST'])
@swag_from("swagger_specs/resumes-analyze.yaml")
# @auth_required()
def analyze_resume(application_id):
    """Analyze a uploaded resume using AI."""
    try:
        service = ResumeParserService()
        result = service.process_application(application_id)

        if not result.get("success"):
            status = result.get("status", 400)
            return jsonify({"error": result.get("error", "Failed to analyze resume")}), status

        return jsonify({
            "message": "Resume analyzed successfully",
            "application_id": result.get("application_id"),
            "job_id": result.get("job_id"),
            "ai_output_structured": result.get("ai_output_structured"),
        }), 200
    except ValueError as ve:
        return jsonify({"error": str(ve)}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Failed to analyze resume: {str(e)}"}), 500


@app.route('/api/applications/<application_id>/resume', methods=['POST'])
@swag_from("swagger_specs/applications-resume-upload.yaml")
# @auth_required()
def upload_resume(application_id):
    """Upload a resume file using Supabase helper and store the generated URL on the application."""
    try:
        application = Application.query.get(application_id)
        if not application:
            return jsonify({"error": "Application not found"}), 404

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
            applicant_id=application.applicant_id,
            file_data=file.read(),
            file_name=filename
        )
        if not upload_result.get("success"):
            return jsonify({"error": "Upload to Supabase failed", "details": upload_result.get("error")}), 502

        storage_path = upload_result["storage_path"]
        signed_url = get_signed_resume_url(storage_path, expiry_seconds=24 * 60 * 60)
        if not signed_url:
            return jsonify({"error": "Failed to generate resume URL"}), 502

        application.resume_storage_path = storage_path
        db.session.commit()

        return jsonify({
            "message": "Resume uploaded successfully",
            "application_id": str(application.id),
            "resume_file_url": signed_url
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Failed to upload resume: {str(e)}"}), 500


@app.route('/api/applications', methods=['POST'])
@swag_from("swagger_specs/applications-create.yaml")
# @auth_required()
def create_application():
    """Create a new application. Used for testing upload_resume and analyze_resume routes."""
    try:
        data = request.get_json() or {}

        # Validate required fields
        if 'job_id' not in data:
            return jsonify({"error": "job_id is required"}), 400
        if 'applicant_id' not in data:
            return jsonify({"error": "applicant_id is required"}), 400

        job_id = data['job_id']
        applicant_id = data['applicant_id']

        # Validate that job_post exists
        job_post = JobPost.query.get(job_id)
        if not job_post:
            return jsonify({"error": "Job post not found"}), 404

        # Validate that user exists
        user = User.query.get(applicant_id)
        if not user:
            return jsonify({"error": "User not found"}), 404

        # Create application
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
                duration_minutes=20,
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

@app.route("/api/job-posts/<job_post_id>/candidates", methods=["GET"])
#@auth_required("token")
#@roles_required("hr")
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