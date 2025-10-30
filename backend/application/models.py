from flask_sqlalchemy import SQLAlchemy
from flask_security import UserMixin, RoleMixin
from sqlalchemy.dialects.postgresql import UUID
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
    roles = db.Relationship('Role', backref = 'bearers', secondary='user_roles')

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
    location = db.Column(db.String(255))
    employment_type = db.Column(db.String(50))
    experience_years = db.Column(db.String(50))
    salary_range = db.Column(db.String(100))
    responsibilities = db.Column(db.Text)
    required_skills = db.Column(db.Text)
    company_overview = db.Column(db.Text)
    benefits = db.Column(db.Text)
    keywords = db.Column(db.Text)
    generated_description = db.Column(db.Text)
    requirements = db.Column(db.Text)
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

