from flask import current_app as app, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_security import auth_required, current_user
from sqlalchemy import text
from werkzeug.utils import secure_filename
import os
import uuid
from datetime import datetime
from .models import db, Application, JobPost, ResumeParsingData
from .services.resume_parser import ResumeParserService 
from .services.jd_generator import JDGeneratorService
import requests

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



@app.route('/api/resumes/<resume_id>/analyze', methods=['POST'])
# @auth_required()
def analyze_resume(resume_id):
    """Analyze a uploaded resume using AI."""
    try:
        service = ResumeParserService()
        result = service.process_application(resume_id)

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
# @auth_required()
def upload_resume(application_id):
    """Upload a resume file to Supabase Storage and save its URL to Application.resume_file_url."""
    try:
        # Validate application exists
        application = Application.query.get(application_id)
        if not application:
            return jsonify({"error": "Application not found"}), 404

        # Validate file presence
        if 'file' not in request.files:
            return jsonify({"error": "No file part in the request"}), 400
        file = request.files['file']
        if file.filename == '':
            return jsonify({"error": "No selected file"}), 400

        # Basic mime/extension check (accept common resume types; PDF preferred)
        filename = secure_filename(file.filename)
        ext = os.path.splitext(filename)[1].lower()
        allowed_ext = {'.pdf'}
        if ext not in allowed_ext:
            return jsonify({"error": "Only PDF files are allowed"}), 400

        # Supabase configuration
        supabase_url = os.environ.get("SUPABASE_URL")
        supabase_key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY") or os.environ.get("SUPABASE_ANON_KEY")
        bucket = os.environ.get("SUPABASE_BUCKET", "resumes")
        if not supabase_url or not supabase_key:
            return jsonify({"error": "Supabase configuration missing (SUPABASE_URL/SUPABASE_SERVICE_ROLE_KEY)"}), 500

        # Prepare upload path
        object_path = f"applications/{application_id}/{uuid.uuid4()}{ext}"
        upload_url = f"{supabase_url}/storage/v1/object/{bucket}/{object_path}"

        # Upload via REST
        headers = {
            "Authorization": f"Bearer {supabase_key}",
            "apikey": supabase_key,
            "x-upsert": "true",
            "Content-Type": "application/pdf"
        }
        file_bytes = file.read()
        resp = requests.post(upload_url, headers=headers, data=file_bytes, timeout=60)
        if resp.status_code not in (200, 201):
            try:
                err_json = resp.json()
            except Exception:
                err_json = {"message": resp.text}
            return jsonify({"error": "Upload to Supabase failed", "details": err_json}), 502

        # Build public URL (requires bucket to be public). If private, switch to signed URL flow.
        public_url = f"{supabase_url}/storage/v1/object/public/{bucket}/{object_path}"

        # Persist URL on the application
        application.resume_file_url = public_url
        db.session.commit()

        return jsonify({
            "message": "Resume uploaded successfully",
            "application_id": str(application.id),
            "resume_file_url": public_url
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": f"Failed to upload resume: {str(e)}"}), 500


@app.route('/api/job-descriptions/generate', methods=['POST'])
# @auth_required()
def generate_job_description():
    """Generate a job description using AI and save it to the database."""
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
        jd_json = generator.generate(data)

        # Create and save JobPost with all parameters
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
            generated_jd=jd_json,
            hr_manager_id=getattr(current_user, 'id', None),
            # hr_manager_id=current_user.id,
            status=data.get('status', 'Draft') #optional
        )

        db.session.add(job_post)
        db.session.commit()

        return jsonify({
            'message': 'Job description generated and created successfully',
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
@auth_required()
def list_job_descriptions():
    try:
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
                'hr_manager_id': str(jp.hr_manager_id)
            } for jp in job_posts]
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to retrieve job descriptions: {str(e)}'}), 500


@app.route('/api/job-descriptions/<job_description_id>', methods=['GET'])
@auth_required()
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
            'company_overview', 'benefits', 'keywords', 'status'
        ]
        
        # Update fields if provided
        for field in updatable_fields:
            if field in data:
                setattr(job_post, field, data[field])
        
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
        job_post.generated_jd = {'markdown': generator.generate(params)}
        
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