from flask_sqlalchemy import SQLAlchemy
from flask_security import UserMixin, RoleMixin
from sqlalchemy.dialects.postgresql import UUID, JSON
import uuid
db = SQLAlchemy()


class User(db.Model, UserMixin):
    __tablename__ = 'user'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name=db.Column(db.String, nullable=False)
    email = db.Column(db.String, unique = True, nullable = False)
    password = db.Column(db.String, nullable = False)
    active = db.Column(db.Boolean, default = True)
    fs_uniquifier = db.Column(db.String, unique = True, nullable = False)
    joined_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    google_id = db.Column(db.String(80), nullable=True)
    roles = db.Relationship('Role', backref = 'bearers', secondary='user_roles')
    applications = db.relationship('Application', backref='applicant')
    job_posts = db.relationship('JobPost', backref='hr_manager')

class Role(db.Model, RoleMixin):
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String, unique = True, nullable  = False)
    description = db.Column(db.String, nullable = False)

class UserRoles(db.Model):
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'),nullable=False)
    role_id = db.Column(UUID(as_uuid=True), db.ForeignKey('role.id'),nullable=False)


class JobDescription(db.Model):
    __tablename__ = 'job_descriptions'
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=False)
    department = db.Column(db.String(255)) #will not be using level of employment
    location = db.Column(db.String(255))
    employment_type = db.Column(db.String(50))
    experience_years = db.Column(db.String(50))
    salary_range = db.Column(db.String(100))
    responsibilities = db.Column(db.Text)
    required_skills = db.Column(db.Text)
    benefits = db.Column(db.Text)
    keywords = db.Column(db.Text)
    generated_description = db.Column(db.JSON)
    created_by = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    creator = db.relationship('User', backref='job_descriptions')
    resumes = db.relationship('Resume', backref='job_description', lazy='dynamic')


class Resume(db.Model):
    __tablename__ = 'resumes'
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    file_size = db.Column(db.Integer, nullable=False)
    extracted_text = db.Column(db.Text)
    
    # Analysis results
    analysis_result = db.Column(db.JSON)  
    decision = db.Column(db.String(100))  
    skills_match_percentage = db.Column(db.Float)
    is_eligible = db.Column(db.Boolean, default=False)
    
    # Metadata
    uploaded_by = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=False)
    job_description_id = db.Column(UUID(as_uuid=True), db.ForeignKey('job_descriptions.id'), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    analyzed_at = db.Column(db.DateTime)
    
    # Relationships
    uploader = db.relationship('User', backref='uploaded_resumes')
    
    def to_dict(self):
        """Convert resume instance to dictionary for API responses."""
        return {
            'id': str(self.id),
            'filename': self.filename,
            'original_filename': self.original_filename,
            'file_size': self.file_size,
            'analysis_result': self.analysis_result,
            'decision': self.decision,
            'skills_match_percentage': self.skills_match_percentage,
            'is_eligible': self.is_eligible,
            'uploaded_by': str(self.uploaded_by),
            'job_description_id': str(self.job_description_id),
            'uploaded_at': self.uploaded_at.isoformat() if self.uploaded_at else None,
            'analyzed_at': self.analyzed_at.isoformat() if self.analyzed_at else None
        }

class JobPost(db.Model):
    __tablename__ = 'job_post'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=False)
    employment_type = db.Column(db.String(50))
    experience_years = db.Column(db.String(50))
    salary_range = db.Column(db.String(100))
    education_level = db.Column(db.String(100))
    responsibilities = db.Column(db.Text)
    required_skills = db.Column(db.Text)
    company_overview = db.Column(db.Text)
    benefits = db.Column(db.Text)
    keywords = db.Column(db.Text)
    department = db.Column(db.String(100))
    location = db.Column(db.String(100))
    status = db.Column(db.String(50), default='Draft')
    generated_jd = db.Column(db.JSON)
    hr_manager_id = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'))
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    applications = db.relationship('Application', backref='job_post')
    aiscreeningtest = db.relationship('AiScreeningTest', backref='job_post', uselist=False)

class Application(db.Model):
    __tablename__ = 'application'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    status = db.Column(db.String(50), default='Applied')
    ai_score = db.Column(db.Float) 
    application_date = db.Column(db.DateTime, default=db.func.current_timestamp())
    resume_file_url = db.Column(db.Text) 
    job_id = db.Column(UUID(as_uuid=True), db.ForeignKey('job_post.id'), nullable=False)
    applicant_id = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=False)
    resumeparsingdata = db.relationship('ResumeParsingData', backref='application', uselist=False)

class ResumeParsingData(db.Model):
    __tablename__ = 'resume_parsing_data'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    application_id = db.Column(UUID(as_uuid=True), db.ForeignKey('application.id'), unique=True, nullable=False)
    raw_text = db.Column(db.Text) 
    ai_output_structured = db.Column(JSON) 
    # {
    #     "parsing_audit": {
    #         "model_version": "gemini-2.0-Flash",
    #         "parsing_status": "Success",
    #         "parsed_at": "2025-11-08T10:56:56Z",
    #         "error_log": null,
    #         "processing_time_ms": 5300
    #     },
    
    #     "extraction_summary": {
    #         "total_experience_years": 8.5,
    #         "latest_role": "Senior Software Developer",
    #         "latest_company": "Tech Solutions Inc.",
    #         "is_prefill_successful": true,
    #         "red_flags": [
    #             "Career Gap > 1 Year (2018-2019)",
    #             "Non-matching location preference"
    #         ],
    #         "ai_tags": [
    #             "Deep Learning",
    #             "Front-End Focus",
    #             "Mentorship Experience"
    #         ]
    #     },
    
    #     "structured_data": {
    #         "contact_info": {
    #             "linkedin_url": "linkedin.com/in/applicant",
    #             "portfolio_url": "github.com/applicant_dev"
    #         },
    #         "skills": [
    #             {
    #                 "name": "Python",
    #                 "level": "Expert",
    #                 "years": 5
    #             },
    #             {
    #                 "name": "Flask",
    #                 "level": "Intermediate",
    #                 "years": 2
    #             }
    #         ],
    #         "education_history": [
    #             {
    #                 "degree": "Master of Science in CS",
    #                 "institution": "IIT Madras",
    #                 "end_date": "2020-05-30"
    #             }
    #         ],
    #         "work_experience": [
    #             {
    #                 "title": "Senior Software Developer",
    #                 "company": "Tech Solutions Inc.",
    #                 "start_date": "2020-06-01",
    #                 "is_current": true,
    #                 "highlights": [
    #                 "Led migration of backend services.",
    #                 "Improved latency by 25%."
    #                 ]
    #             }
    #         ]
    #     },
        
    #     "ai_assessment": {
    #         "ai_summary": "Highly experienced candidate with a strong foundation in Python/Flask and leadership potential. Technical depth is excellent, but a significant career gap warrants review.",
    #         "overall_fit_score": 0.87,
    #         "match_breakdown": {
    #           "experience_relevance_score": 0.85, 
    #           "skills_overlap_score": 0.95, 
    #           "education_level_score": 1.0, 
    #           "total_calculated_score": 0.87
    #         }
    #     }
    # }

class AiScreeningTest(db.Model):
    __tablename__ = 'ai_screening_test'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(255), nullable=False) 
    description = db.Column(db.Text)
    duration_minutes = db.Column(db.Integer, default=10)
    job_post_id = db.Column(UUID(as_uuid=True), db.ForeignKey('job_post.id'),unique=True)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    candidate_test_results = db.relationship('CandidateTestResult', backref='ai_screening_test')
    

class CandidateTestResult(db.Model):
    __tablename__ = 'candidate_test_result'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    status = db.Column(db.String(50), default='Scheduled')
    scheduled_at = db.Column(db.DateTime, default=db.func.current_timestamp(), nullable=False)
    expiry_date = db.Column(db.DateTime, nullable=False) 
    application_id = db.Column(UUID(as_uuid=True), db.ForeignKey('application.id'), unique=True, nullable=False)
    test_id = db.Column(UUID(as_uuid=True), db.ForeignKey('ai_screening_test.id'), nullable=False)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    ai_screening_data = db.Column(JSON) 
    conversation = db.Column(JSON)



class SupportTicket(db.Model):
    __tablename__ = 'support_ticket'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    subject = db.Column(db.String(255))
    description = db.Column(db.Text)
    status = db.Column(db.String(50), default='Open')
    ai_category = db.Column(db.String(100))
    ai_priority = db.Column(db.String(50))
    reply_history = db.Column(JSON)
    user_id = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
