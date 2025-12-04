from flask_sqlalchemy import SQLAlchemy
from flask_security import UserMixin, RoleMixin
from sqlalchemy.dialects.postgresql import UUID, JSON
from sqlalchemy import MetaData
import uuid
db = SQLAlchemy(metadata=MetaData(schema="public"))


class UserRoles(db.Model):
    __tablename__ = "user_roles"              
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'),nullable=False)
    role_id = db.Column(UUID(as_uuid=True), db.ForeignKey('role.id'),nullable=False)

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
    roles = db.relationship('Role', backref = 'bearers', secondary=UserRoles.__table__)
    applications = db.relationship('Application', backref='applicant')
    job_posts = db.relationship('JobPost', backref='hr_manager')
    support_tickets = db.relationship('SupportTicket', backref='user')

class Role(db.Model, RoleMixin):
    __tablename__ = "role"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String, unique = True, nullable  = False)
    description = db.Column(db.String, nullable = False)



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

        # format of generated_jd:
        # {
        # "Position": {
        #     "Job_Title": "",
        #     "Department": ""
        # },
        # "Role_Overview": "",
        # "Location": "",
        # "Employment_Type": "",
        # "Experience_Required": "",
        # "Education_Level": "",
        # "Core_Responsibilities": [
        #     "Responsibility 1",
        #     "Responsibility 2",
        #     "Responsibility 3"
        # ],
        # "Skills_Required": [
        #     "Skill 1",
        #     "Skill 2",
        #     "Skill 3"
        # ],
        # "Compensation_and_Benefits": {
        #     "Salary_Range": "",
        #     "Benefits": [
        #     "Benefit 1",
        #     "Benefit 2",
        #     "Benefit 3"
        #     ]
        # },
        # "Company_Overview": "",
        # "Keywords": []
        # }


class Application(db.Model):
    __tablename__ = 'application'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    status = db.Column(db.String(50), default='Applied')
    ai_score = db.Column(db.Float) 
    application_date = db.Column(db.DateTime, default=db.func.current_timestamp())
    profile_id = db.Column(UUID(as_uuid=True), db.ForeignKey('profile.id'))
    job_id = db.Column(UUID(as_uuid=True), db.ForeignKey('job_post.id'), nullable=False)
    applicant_id = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=False)
    resumeparsingdata = db.relationship('ResumeParsingData', backref='application', uselist=False)

class ResumeParsingData(db.Model):
    __tablename__ = 'resume_parsing_data'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    application_id = db.Column(UUID(as_uuid=True), db.ForeignKey('application.id'), unique=True, nullable=False)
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

class SupportChatSession(db.Model):
    __tablename__ = 'support_chat_session'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(64), default='Active') 
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    messages = db.relationship('SupportChatMessage', backref='session')
    ticket = db.relationship('SupportTicket', backref='session', uselist=False)
    user = db.relationship('User', backref='support_sessions') 

class SupportChatMessage(db.Model):
    __tablename__ = 'support_chat_message'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = db.Column(UUID(as_uuid=True), db.ForeignKey('support_chat_session.id'), nullable=False)
    message_text = db.Column(db.Text, nullable=False) 
    sender = db.Column(db.String(64), nullable=False) 
    ai_sentiment = db.Column(db.String(20)) 
    timestamp = db.Column(db.DateTime, default=db.func.current_timestamp())

class SupportTicket(db.Model):
    __tablename__ = 'support_ticket'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = db.Column(UUID(as_uuid=True), db.ForeignKey('support_chat_session.id'), nullable=False)
    subject = db.Column(db.String(255))
    description = db.Column(db.Text)
    status = db.Column(db.String(50), default='Open')
    ai_category = db.Column(db.String(100))
    ai_priority = db.Column(db.String(50))
    reply_history = db.Column(JSON)
    user_id = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())



class HRChatSession(db.Model):
    __tablename__ = 'hr_chat_session'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_post_id = db.Column(UUID(as_uuid=True), db.ForeignKey('job_post.id'), nullable=False)  # Links to JobPost
    hr_user_id = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=False)  # HR user managing the chat
    status = db.Column(db.String(50), default='Active')  # e.g., 'Active', 'Closed'
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())
    messages = db.relationship('HRChatMessage', backref='session', cascade='all, delete-orphan')
    email_logs = db.relationship("EmailActivityLog", backref="session")
    calendar_logs = db.relationship("InterviewSchedule", backref="session")

    job_post = db.relationship("JobPost", backref="chat_sessions")
    hr_user = db.relationship("User")

class HRChatMessage(db.Model):
    __tablename__ = 'hr_chat_message'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = db.Column(UUID(as_uuid=True), db.ForeignKey('hr_chat_session.id'), nullable=False)
    sender = db.Column(db.String(20), nullable=False)   # "HR" or "AI"
    message_text = db.Column(db.Text, nullable=False)
    meta_data = db.Column(JSON)  # tool_calls, UI components, agent state, etc.

    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())



class EmailActivityLog(db.Model):
    __tablename__ = "email_activity_log"
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    session_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("hr_chat_session.id"),
        nullable=False
    )

    job_post_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("job_post.id"),
        nullable=False
    )

    hr_user_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("user.id"),
        nullable=False
    )

    applicant_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("user.id"),
        nullable=True
    )

    recipient_email = db.Column(db.String, nullable=False)
    email_subject = db.Column(db.Text, nullable=False)
    email_body = db.Column(db.Text, nullable=False)
    email_status = db.Column(db.String(50), nullable=False)  
    email_thread_id = db.Column(db.String , nullable=True)
    reason = db.Column(db.Text) 
    sent_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    job_post = db.relationship("JobPost")
    hr_user = db.relationship("User", foreign_keys=[hr_user_id])
    applicant = db.relationship("User", foreign_keys=[applicant_id])


class InterviewSchedule(db.Model):
    __tablename__ = 'interview_schedule'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = db.Column(UUID(as_uuid=True), db.ForeignKey('hr_chat_session.id'))  # Link to session
    job_post_id = db.Column(UUID(as_uuid=True), db.ForeignKey('job_post.id'), nullable=False)
    application_id = db.Column(UUID(as_uuid=True), db.ForeignKey('application.id'), nullable=False)
    google_event_id = db.Column(db.String, nullable=False) 
    google_event_title = db.Column(db.String, nullable=False)
    google_event_description = db.Column(db.Text)
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    timezone = db.Column(db.String(64), default="Asia/Kolkata")
    meet_link = db.Column(db.String) 
    scheduled_at = db.Column(db.DateTime, nullable=False)
    duration_minutes = db.Column(db.Integer, default=60)
    attendees_emails = db.Column(db.JSON)
    status = db.Column(db.String(50), default='Scheduled')  
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
    updated_at = db.Column(db.DateTime, default=db.func.current_timestamp(), onupdate=db.func.current_timestamp())
    job_post = db.relationship("JobPost")
    application = db.relationship("Application" , backref="interview_schedules")


class Profile(db.Model):
    __tablename__ = 'profile'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'), unique=True, nullable=False)
    personal_info = db.Column(JSON)
    education = db.Column(JSON)
    skills = db.Column(JSON)
    professional_experience = db.Column(JSON)
    projects = db.Column(JSON)
    achievements = db.Column(JSON)
    professional_summary = db.Column(db.Text)
    #resume_storage_path = db.Column(db.Text)
    applications = db.relationship("Application", backref="profile")