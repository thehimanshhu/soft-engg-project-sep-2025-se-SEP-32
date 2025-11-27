import os
import uuid
from dotenv import load_dotenv
from flask_security.utils import hash_password
from flask import current_app as app
from .models import db, JobPost, Application, ResumeParsingData,  SupportTicket , SupportChatSession

load_dotenv()
def create_initial_data():
    db.create_all()
    with app.app_context():
        datastore = app.security.datastore
        initial_roles = {
            "hr": "hr-manager",
            "applicant": "job-applicant",
            "support" : "support-staff"
        }

        for role_name, role_desc in initial_roles.items():
            if not datastore.find_role(role=role_name):
                datastore.create_role(name=role_name, description=role_desc)
                print(f"Role '{role_name}' created.")

        hr_email = 'datasci.quest@gmail.com'

        if not datastore.find_user(email=hr_email):
            hr_password = 'supersecretpassword'

            hr_user = datastore.create_user(
                name='HR User',
                email=hr_email,
                password=hash_password(hr_password),
                roles=["hr"]
            )
        if not datastore.find_user(email="applicant1@gmail.com"):
            applicant_user = datastore.create_user(
                name='Applicant One',
                email="applicant1@gmail.com",
                password=hash_password("applicantpassword"),
                roles=["applicant"]
            )
        if not datastore.find_user(email="himanshusaini0825@gmail.com"):
            applicant_user = datastore.create_user(
                name='Applicant One',
                email="himanshusaini0825@gmail.com",
                password=hash_password("applicantpassword"),
                roles=["applicant"]
            )
        if not datastore.find_user(email="support1@gmail.com"):
            support_user = datastore.create_user(
                name='Support One',
                email="support1@gmail.com",
                password=hash_password("supportpassword"),
                roles=["support"]
            )
        hr_user = datastore.find_user(email=hr_email)
        existing_job = db.session.query(JobPost).first()
        if not existing_job and hr_user:
            seed_jobs = [
                {
                    "title": "Senior Backend Engineer",
                    "description": "Build and maintain scalable backend services and APIs.",
                    "employment_type": "Full-time",
                    "experience_years": "5+",
                    "salary_range": "120000-150000",
                    "education_level": "Bachelor's in CS or related",
                    "responsibilities": "Design APIs, mentor junior devs, own services end-to-end.",
                    "required_skills": "Python, Flask, SQL, Docker, Kubernetes",
                    "company_overview": "We build next-gen hiring tools for fast-growing teams.",
                    "benefits": "Health insurance, flexible hours, remote-first",
                    "keywords": "backend,python,flask,api",
                    "department": "Engineering",
                    "location": "Remote",
                    "status": "Published",
                    "generated_jd": {
                        "summary": "Senior Backend Engineer responsible for backend services and APIs.",
                        "responsibilities": [
                            "Design APIs",
                            "Own services end-to-end",
                            "Mentor junior devs"
                        ],
                        "skills": ["Python", "Flask", "SQL", "Docker", "Kubernetes"],
                        "level": "Senior"
                    },
                },
                {
                    "title": "Product Designer",
                    "description": "Lead design efforts for our web and mobile products.",
                    "employment_type": "Full-time",
                    "experience_years": "3-6",
                    "salary_range": "80000-110000",
                    "education_level": "Design degree or equivalent experience",
                    "responsibilities": "Create wireframes, mockups, and collaborate with PM/engineering.",
                    "required_skills": "Figma, prototyping, user research",
                    "company_overview": "Design-first startup focused on recruitment UX.",
                    "benefits": "Paid time off, learning budget",
                    "keywords": "design,ux,ui,product",
                    "department": "Product",
                    "location": "Hybrid - SF",
                    "status": "Published",
                    "generated_jd": {
                        "summary": "Product Designer to lead UX and product design across web and mobile.",
                        "responsibilities": [
                            "Create wireframes and mockups",
                            "Conduct user research",
                            "Collaborate with PMs and engineers"
                        ],
                        "skills": ["Figma", "Prototyping", "User Research"],
                        "level": "Mid"
                    },
                },
                {
                    "title": "Data Scientist",
                    "description": "Develop models and insights to improve candidate matching.",
                    "employment_type": "Full-time",
                    "experience_years": "2-4",
                    "salary_range": "90000-120000",
                    "education_level": "Master's preferred",
                    "responsibilities": "Build ML pipelines, evaluate model performance.",
                    "required_skills": "Python, pandas, sklearn, SQL",
                    "company_overview": "Small team applying ML to hiring problems.",
                    "benefits": "401k, remote stipend",
                    "keywords": "data,ml,ai",
                    "department": "Data",
                    "location": "Remote",
                    "status": "Draft",
                    "generated_jd": {
                        "summary": "Data Scientist building models and ML pipelines to improve candidate matching.",
                        "responsibilities": [
                            "Build ML pipelines",
                            "Evaluate model performance",
                            "Collaborate with engineers to productionize models"
                        ],
                        "skills": ["Python", "pandas", "sklearn", "SQL"],
                        "level": "Intermediate"
                    },
                }
            ]

            for j in seed_jobs:
                job = JobPost(
                    title=j["title"],
                    description=j["description"],
                    employment_type=j.get("employment_type"),
                    experience_years=j.get("experience_years"),
                    salary_range=j.get("salary_range"),
                    education_level=j.get("education_level"),
                    responsibilities=j.get("responsibilities"),
                    required_skills=j.get("required_skills"),
                    company_overview=j.get("company_overview"),
                    benefits=j.get("benefits"),
                    keywords=j.get("keywords"),
                    department=j.get("department"),
                    location=j.get("location"),
                    status=j.get("status", "Draft"),
                    generated_jd=j.get("generated_jd"),
                    hr_manager_id=hr_user.id
                )
                db.session.add(job)
            print(f"Added {len(seed_jobs)} seed job posts.")

        db.session.commit()

        first_job = db.session.query(JobPost).filter_by(title="Senior Backend Engineer").first()
        applicant = datastore.find_user(email="applicant1@gmail.com")
        if first_job and applicant:
            existing_app = db.session.query(Application).filter_by(job_id=first_job.id, applicant_id=applicant.id).first()
            if not existing_app:
                application = Application(
                    status="Applied",
                    ai_score=None,
                    resume_storage_path="uploads/resumes/applicant1_resume.pdf",
                    job_id=first_job.id,
                    applicant_id=applicant.id
                )
                db.session.add(application)
                db.session.flush()

                parsing_sample = {
                    "parsing_audit": {
                        "model_version": "local-parser-1.0",
                        "parsing_status": "Success"
                    },
                    "extraction_summary": {
                        "total_experience_years": 4,
                        "latest_role": "Software Engineer",
                        "ai_tags": ["Python", "Flask"]
                    },
                    "structured_data": {
                        "skills": [
                            {"name": "Python", "level": "Advanced", "years": 4}
                        ],
                        "education_history": [
                            {"degree": "B.Tech", "institution": "Example University", "end_date": "2020-05-30"}
                        ]
                    },
                    "ai_assessment": {
                        "overall_fit_score": 0.75
                    }
                }

                resume_data = ResumeParsingData(application_id=application.id, ai_output_structured=parsing_sample)
                db.session.add(resume_data)
                db.session.commit()
                print("Created application and resume parsing data for 'Senior Backend Engineer'.")
        applicant2 = datastore.find_user(email="himanshusaini0825@gmail.com")
        if first_job and applicant2:
            existing_app = db.session.query(Application).filter_by(job_id=first_job.id, applicant_id=applicant2.id).first()
            if not existing_app:
                application2 = Application(
                    status="Applied",
                    ai_score=None,
                    resume_storage_path="uploads/resumes/applicant2_resume.pdf",
                    job_id=first_job.id,
                    applicant_id=applicant2.id
                )
                db.session.add(application2)
                db.session.flush()

                parsing_sample = {
                    "parsing_audit": {
                        "model_version": "local-parser-1.0",
                        "parsing_status": "Success"
                    },
                    "extraction_summary": {
                        "total_experience_years": 4,
                        "latest_role": "Software Engineer",
                        "ai_tags": ["Python", "Flask"]
                    },
                    "structured_data": {
                        "skills": [
                            {"name": "Python", "level": "Advanced", "years": 4}
                        ],
                        "education_history": [
                            {"degree": "B.Tech", "institution": "Example University", "end_date": "2020-05-30"}
                        ]
                    },
                    "ai_assessment": {
                        "overall_fit_score": 0.75
                    }
                }

                resume_data = ResumeParsingData(application_id=application2.id, ai_output_structured=parsing_sample)
                db.session.add(resume_data)
                db.session.commit()
                print("Created application and resume parsing data for 'Senior Backend Engineer'.")
            #     class SupportTicket(db.Model):
            #         __tablename__ = 'support_ticket'
            #         id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
            #         session_id = db.Column(UUID(as_uuid=True), db.ForeignKey('support_chat_session.id'), nullable=False)
            #         subject = db.Column(db.String(255))
            #         description = db.Column(db.Text)
            #         status = db.Column(db.String(50), default='Open')
            #         ai_category = db.Column(db.String(100))
            #         ai_priority = db.Column(db.String(50))
            #         reply_history = db.Column(JSON)
            #         user_id = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=False)
            #         created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

            # class SupportChatSession(db.Model):
            #     __tablename__ = 'support_chat_session'
            #     id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
            #     user_id = db.Column(UUID(as_uuid=True), db.ForeignKey('user.id'), nullable=False)
            #     status = db.Column(db.String(64), default='Active') 
            #     created_at = db.Column(db.DateTime, default=db.func.current_timestamp())
            #     messages = db.relationship('SupportChatMessage', backref='session')
            #     ticket = db.relationship('SupportTicket', backref='session', uselist=False)
            #     user = db.relationship('User', backref='support_sessions') 
        if not db.session.query(SupportTicket).first() and not db.session.query(SupportChatSession).first():
            support_user = datastore.find_user(email="support1@gmail.com")
            if support_user:
                chat_session = SupportChatSession(
                    user_id=support_user.id,
                )
                db.session.add(chat_session)
                db.session.flush()

                ticket = SupportTicket(
                    session_id=chat_session.id,
                    subject="Issue with Job Posting",
                    description="There is a problem with the job posting feature.",
                    status="Open",
                    ai_category="Technical Issue",
                    ai_priority="1",
                    reply_history=[],
                    user_id=support_user.id
                )
                db.session.add(ticket)
                db.session.commit()
                print("Created initial support chat session and ticket.")