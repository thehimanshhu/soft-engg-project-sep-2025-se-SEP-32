from flask import current_app as app, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_security import auth_required, current_user
from sqlalchemy import text
from werkzeug.utils import secure_filename
import os
import uuid
from datetime import datetime
from .models import db, Resume, JobDescription
from .services.resume_parser import ResumeParserService, DEFAULT_JOB_DESCRIPTION
from .services.jd_generator import JDGeneratorService
from .services.invite_generator import InviteGeneratorService
from .services.roster_scheduler import RosterSchedulerService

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


@app.route('/api/resumes/upload', methods=['POST'])
@auth_required()
def upload_resume():
    """Upload and analyze a resume PDF file."""
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Check file extension
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'Only PDF files are allowed'}), 400
        
        # Get job description ID from request
        job_description_id = request.form.get('job_description_id')
        if not job_description_id:
            return jsonify({'error': 'Job description ID is required'}), 400
        
        # Verify job description exists
        job_description = JobDescription.query.get(job_description_id)
        if not job_description:
            return jsonify({'error': 'Job description not found'}), 404
        
        # Create upload directory if it doesn't exist
        upload_folder = app.config['UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)
        
        # Generate unique filename
        filename = f"{uuid.uuid4()}_{secure_filename(file.filename)}"
        file_path = os.path.join(upload_folder, filename)
        
        # Save file
        file.save(file_path)
        
        # Get file size
        file_size = os.path.getsize(file_path)
        
        # Create resume record
        resume = Resume(
            filename=filename,
            original_filename=file.filename,
            file_path=file_path,
            file_size=file_size,
            uploaded_by=current_user.id,
            job_description_id=job_description_id
        )
        
        db.session.add(resume)
        db.session.commit()
        
        return jsonify({
            'message': 'Resume uploaded successfully',
            'resume_id': str(resume.id),
            'filename': resume.original_filename
        }), 201
        
    except Exception as e:
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500


@app.route('/api/resumes/<resume_id>/analyze', methods=['POST'])
@auth_required()
def analyze_resume(resume_id):
    """Analyze a uploaded resume using AI."""
    try:
        # Get resume
        resume = Resume.query.get(resume_id)
        if not resume:
            return jsonify({'error': 'Resume not found'}), 404
        
        # Check if user has permission to analyze this resume
        if resume.uploaded_by != current_user.id:
            return jsonify({'error': 'Permission denied'}), 403
        
        # Get job description
        job_description = JobDescription.query.get(resume.job_description_id)
        if not job_description:
            return jsonify({'error': 'Job description not found'}), 404
        
        # Initialize resume parser service
        parser_service = ResumeParserService()
        
        # Read file content
        with open(resume.file_path, 'rb') as f:
            file_content = f.read()
        
        # Analyze resume
        result = parser_service.process_resume_file(file_content, job_description.description)
        
        if not result['success']:
            return jsonify({'error': 'Analysis failed', 'details': result['analysis']}), 500
        
        # Update resume with analysis results
        analysis = result['analysis']
        resume.extracted_text = analysis.get('extracted_text', '')
        resume.analysis_result = analysis
        resume.decision = result['decision']
        resume.is_eligible = 'Eligible' in result['decision']
        resume.analyzed_at = datetime.utcnow()
        
        # Extract skills match percentage if available
        if 'Skills Match' in analysis:
            try:
                skills_match = analysis['Skills Match']
                if isinstance(skills_match, str) and '%' in skills_match:
                    skills_match = float(skills_match.replace('%', ''))
                elif isinstance(skills_match, (int, float)):
                    skills_match = float(skills_match)
                else:
                    skills_match = 0.0
                resume.skills_match_percentage = skills_match
            except (ValueError, TypeError):
                resume.skills_match_percentage = 0.0
        
        db.session.commit()
        
        return jsonify({
            'message': 'Analysis completed successfully',
            'resume': resume.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Analysis failed: {str(e)}'}), 500


@app.route('/api/resumes/<resume_id>', methods=['GET'])
@auth_required()
def get_resume(resume_id):
    try:
        resume = Resume.query.get(resume_id)
        if not resume:
            return jsonify({'error': 'Resume not found'}), 404
        
        # Check if user has permission to view this resume
        if resume.uploaded_by != current_user.id:
            return jsonify({'error': 'Permission denied'}), 403
        
        return jsonify({'resume': resume.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to retrieve resume: {str(e)}'}), 500


@app.route('/api/resumes', methods=['GET'])
@auth_required()
def list_resumes():
    """List all resumes uploaded by the current user."""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        resumes = Resume.query.filter_by(uploaded_by=current_user.id)\
                             .order_by(Resume.uploaded_at.desc())\
                             .paginate(page=page, per_page=per_page, error_out=False)
        
        return jsonify({
            'resumes': [resume.to_dict() for resume in resumes.items],
            'total': resumes.total,
            'pages': resumes.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to retrieve resumes: {str(e)}'}), 500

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
        jd_markdown = generator.generate(data)

        # Create and save JobDescription with all parameters
        job_description = JobDescription(
            title=data['title'],
            description=data['description'],
            department=data.get('department'),
            location=data.get('location'),
            employment_type=data.get('employment_type'),
            experience_years=data.get('experience_years'),
            salary_range=data.get('salary_range'),
            responsibilities=data.get('responsibilities'),
            required_skills=data.get('required_skills'),
            benefits=data.get('benefits'),
            keywords=data.get('keywords'),
            generated_description=jd_markdown,
            created_by=current_user.id
        )

        db.session.add(job_description)
        db.session.commit()

        return jsonify({
            'message': 'Job description generated and created successfully',
            'job_description': {
                'id': str(job_description.id),
                'title': job_description.title,
                'description': job_description.description,
                'department': job_description.department,
                'location': job_description.location,
                'employment_type': job_description.employment_type,
                'experience_years': job_description.experience_years,
                'salary_range': job_description.salary_range,
                'responsibilities': job_description.responsibilities,
                'required_skills': job_description.required_skills,
                'benefits': job_description.benefits,
                'keywords': job_description.keywords,
                'generated_description': job_description.generated_description,
                'created_at': job_description.created_at.isoformat(),
                'created_by': str(job_description.created_by)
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
        job_descriptions = JobDescription.query.filter_by(is_active=True)\
                                             .order_by(JobDescription.created_at.desc())\
                                             .all()
        
        return jsonify({
            'job_descriptions': [{
                'id': str(jd.id),
                'title': jd.title,
                'description': jd.description,
                'is_active': jd.is_active,
                'employment_type': jd.employment_type,
                'created_at': jd.created_at.isoformat(),
                'location': jd.location,
                'salary_range': jd.salary_range,
                'created_by': str(jd.created_by)
            } for jd in job_descriptions]
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to retrieve job descriptions: {str(e)}'}), 500


@app.route('/api/job-descriptions/<job_description_id>', methods=['GET'])
@auth_required()
def get_job_description(job_description_id):
    """Get a specific job description."""
    try:
        job_description = JobDescription.query.get(job_description_id)
        if not job_description:
            return jsonify({'error': 'Job description not found'}), 404
        
        return jsonify({
            'job_description': {
                'id': str(job_description.id),
                'title': job_description.title,
                'description': job_description.description,
                'department': job_description.department,
                'location': job_description.location,
                'employment_type': job_description.employment_type,
                'experience_years': job_description.experience_years,
                'salary_range': job_description.salary_range,
                'responsibilities': job_description.responsibilities,
                'required_skills': job_description.required_skills,
                'benefits': job_description.benefits,
                'keywords': job_description.keywords,
                'generated_description': job_description.generated_description,
                'is_active': job_description.is_active,
                'created_at': job_description.created_at.isoformat(),
                'updated_at': job_description.updated_at.isoformat() if job_description.updated_at else None,
                'created_by': str(job_description.created_by)
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Failed to retrieve job description: {str(e)}'}), 500


@app.route('/api/job-descriptions/<job_description_id>', methods=['PUT'])
@auth_required()
def update_job_description(job_description_id):
    """Update a job description. Allows editing all fields including regenerating the description."""
    try:
        job_description = JobDescription.query.get(job_description_id)
        if not job_description:
            return jsonify({'error': 'Job description not found'}), 404
        
        # Check if user has permission to edit (only creator can edit)
        if job_description.created_by != current_user.id:
            return jsonify({'error': 'Permission denied. You can only edit your own job descriptions.'}), 403
        
        data = request.get_json() or {}
        
        # Allowed fields that can be updated
        updatable_fields = [
            'title', 'description', 'department', 'location', 
            'employment_type', 'experience_years', 'salary_range',
            'responsibilities', 'required_skills', 'benefits', 
            'keywords', 'generated_description', 'is_active'
        ]
        
        # Update fields if provided
        for field in updatable_fields:
            if field in data:
                setattr(job_description, field, data[field])
        
        generator = JDGeneratorService()
        params = {
            'title': job_description.title,
            'description': job_description.description,
            'department': job_description.department,
            'location': job_description.location,
            'employment_type': job_description.employment_type,
            'experience_years': job_description.experience_years,
            'salary_range': job_description.salary_range,
            'responsibilities': job_description.responsibilities,
            'required_skills': job_description.required_skills,
            'benefits': job_description.benefits,
            'keywords': job_description.keywords,
        }
        job_description.generated_description = generator.generate(params)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Job description updated successfully',
            'job_description': {
                'id': str(job_description.id),
                'title': job_description.title,
                'description': job_description.description,
                'department': job_description.department,
                'location': job_description.location,
                'employment_type': job_description.employment_type,
                'experience_years': job_description.experience_years,
                'salary_range': job_description.salary_range,
                'responsibilities': job_description.responsibilities,
                'required_skills': job_description.required_skills,
                'benefits': job_description.benefits,
                'keywords': job_description.keywords,
                'generated_description': job_description.generated_description,
                'is_active': job_description.is_active,
                'created_at': job_description.created_at.isoformat(),
                'updated_at': job_description.updated_at.isoformat() if job_description.updated_at else None,
                'created_by': str(job_description.created_by)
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
        job_description = JobDescription.query.get(job_description_id)
        if not job_description:
            return jsonify({'error': 'Job description not found'}), 404
        
        # Check if user has permission to delete (only creator can delete)
        if job_description.created_by != current_user.id:
            return jsonify({'error': 'Permission denied. You can only delete your own job descriptions.'}), 403
        
        # Store title for response message
        title = job_description.title
        
        # Delete the job description
        db.session.delete(job_description)
        db.session.commit()
        
        return jsonify({
            'message': f'Job description "{title}" deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to delete job description: {str(e)}'}), 500


@app.route('/api/interviews/invite', methods=['POST'])
@auth_required()
def generate_interview_invite():
    """Generate professional interview invite email text, meeting link, and ICS."""
    try:
        data = request.get_json() or {}

        required = [
            'candidate_name', 'candidate_email', 'role', 'start_datetime',
            'end_datetime', 'organizer_email'
        ]
        missing = [k for k in required if not data.get(k)]
        if missing:
            return jsonify({'error': f"Missing required fields: {', '.join(missing)}"}), 400

        generator = InviteGeneratorService()
        result = generator.generate_invite(data)

        return jsonify(result), 200
    except ValueError as ve:
        return jsonify({'error': str(ve)}), 400
    except Exception as e:
        return jsonify({'error': f'Failed to generate invite: {str(e)}'}), 500


@app.route('/api/rosters/schedule', methods=['POST'])
@auth_required()
def schedule_roster():
    """Create an interview roster for given candidates, interviewers, and time slots."""
    try:
        data = request.get_json() or {}

        for key in ["candidates", "interviewers", "time_slots"]:
            if not data.get(key):
                return jsonify({'error': f"Missing required field: {key}"}), 400

        scheduler = RosterSchedulerService()
        result = scheduler.schedule(data)
        return jsonify(result), 200
    except ValueError as ve:
        return jsonify({'error': str(ve)}), 400
    except Exception as e:
        return jsonify({'error': f'Failed to schedule roster: {str(e)}'}), 500


@app.route('/api/rosters/reschedule', methods=['POST'])
@auth_required()
def reschedule_roster():
    """Reschedule interview roster with updated constraints/time slots."""
    try:
        data = request.get_json() or {}

        for key in ["candidates", "interviewers", "time_slots"]:
            if not data.get(key):
                return jsonify({'error': f"Missing required field: {key}"}), 400

        scheduler = RosterSchedulerService()
        result = scheduler.reschedule(data)
        return jsonify(result), 200
    except ValueError as ve:
        return jsonify({'error': str(ve)}), 400
    except Exception as e:
        return jsonify({'error': f'Failed to reschedule roster: {str(e)}'}), 500
