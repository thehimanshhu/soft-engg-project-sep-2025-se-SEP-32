from flask import current_app as app, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_security import auth_required, current_user
from sqlalchemy import text
from werkzeug.utils import secure_filename
import os
import uuid
from datetime import datetime
from .models import db, Application, JobPost, ResumeParsingData, User
from .services.resume_parser import ResumeParserService
from .services.jd_generator import JDGeneratorService
from .services.autofillForm import AutofillFormService
from .storage import upload_resume_file, get_signed_resume_url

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

@app.route('/api/autofill-form', methods=['POST'])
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