import os
import uuid
from dotenv import load_dotenv
from flask_security.utils import hash_password
from flask import current_app as app
from .models import db, JobPost, Application, ResumeParsingData,  SupportTicket , SupportChatSession

load_dotenv()
def create_initial_data():
    # db.create_all()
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
                     "title": "Frontend Developer",
                     "description": "We are looking for a skilled Frontend Developer to join our team. You will be responsible for building responsive web applications using modern technologies.",
                     "employment_type": "Full-time",
                     "experience_years": "2+",
                     "salary_range": "₹6,00,000 - ₹8,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "Vue.js, HTML, CSS, JavaScript, REST APIs, Git",
                     "keywords": "frontend,vue,javascript,web",
                     "department": "Engineering",
                     "location": "Bangalore, Karnataka",
                     "status": "Published",
                     "generated_jd": {
                         "summary": "Frontend Developer responsible for building responsive web applications.",
                         "responsibilities": ["Build responsive web applications", "Work with modern technologies", "Collaborate with team"],
                         "skills": ["Vue.js", "HTML", "CSS", "JavaScript", "REST APIs", "Git"],
                         "level": "Senior"
                     },
                 },
                 {
                     "title": "Backend Engineer",
                     "description": "Join our backend team to develop scalable server-side applications. Work with Node.js, databases, and cloud services.",
                     "employment_type": "Full-time",
                     "experience_years": "3+",
                     "salary_range": "₹7,00,000 - ₹10,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "Node.js, Express, SQL, NoSQL, AWS, REST APIs",
                     "keywords": "backend,nodejs,express,aws",
                     "department": "Engineering",
                     "location": "Mumbai, Maharashtra",
                     "status": "Published",
                     "generated_jd": {
                         "summary": "Backend Engineer developing scalable server-side applications.",
                         "responsibilities": ["Design scalable APIs", "Work with databases", "Deploy to cloud services"],
                         "skills": ["Node.js", "Express", "SQL", "NoSQL", "AWS", "REST APIs"],
                         "level": "Senior"
                     },
                 },
                 {
                     "title": "Full Stack Developer",
                     "description": "Seeking a versatile Full Stack Developer to work on both frontend and backend technologies. Help us build innovative web solutions.",
                     "employment_type": "Full-time",
                     "experience_years": "2-4",
                     "salary_range": "₹5,50,000 - ₹7,50,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "MongoDB, Express, React, Node.js, JavaScript",
                     "keywords": "fullstack,mern,react,nodejs",
                     "department": "Engineering",
                     "location": "Pune, Maharashtra",
                     "status": "closed",
                     "generated_jd": {
                         "summary": "Full Stack Developer working on MERN stack applications.",
                         "responsibilities": ["Build frontend and backend", "Design databases", "Deploy applications"],
                         "skills": ["MongoDB", "Express", "React", "Node.js", "JavaScript"],
                         "level": "Mid"
                     },
                 },
                 {
                     "title": "UI/UX Designer",
                     "description": "Create beautiful and user-friendly interfaces for our web and mobile applications. Collaborate with developers to bring designs to life.",
                     "employment_type": "Full-time",
                     "experience_years": "2-4",
                     "salary_range": "₹4,50,000 - ₹6,50,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "Figma, Sketch, User Research, Prototyping, Design Systems",
                     "keywords": "design,ui,ux,figma",
                     "department": "Design",
                     "location": "Noida, Uttar Pradesh",
                     "status": "Published",
                     "generated_jd": {
                         "summary": "UI/UX Designer creating user-friendly interfaces.",
                         "responsibilities": ["Design interfaces", "Conduct user research", "Create prototypes"],
                         "skills": ["Figma", "Sketch", "User Research", "Prototyping", "Design Systems"],
                         "level": "Mid"
                     },
                 },
                 {
                     "title": "DevOps Engineer",
                     "description": "Manage our infrastructure and deployment pipelines. Ensure reliable and scalable systems for our applications.",
                     "employment_type": "Full-time",
                     "experience_years": "3+",
                     "salary_range": "₹8,00,000 - ₹12,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "Docker, Kubernetes, CI/CD, AWS, Python, Bash",
                     "keywords": "devops,docker,kubernetes,aws",
                     "department": "Infrastructure",
                     "location": "Hyderabad, Telangana",
                     "status": "Published",
                     "generated_jd": {
                         "summary": "DevOps Engineer managing infrastructure and deployment pipelines.",
                         "responsibilities": ["Manage infrastructure", "Setup CI/CD", "Monitor systems"],
                         "skills": ["Docker", "Kubernetes", "CI/CD", "AWS", "Python", "Bash"],
                         "level": "Senior"
                     },
                 },
                 {
                     "title": "Data Analyst",
                     "description": "Analyze data to provide insights for business decisions. Work with large datasets and create visualizations.",
                     "employment_type": "Full-time",
                     "experience_years": "2-3",
                     "salary_range": "₹4,00,000 - ₹6,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "SQL, Python, Tableau, Power BI, Statistics",
                     "keywords": "data,analytics,sql,tableau",
                     "department": "Analytics",
                     "location": "Chennai, Tamil Nadu",
                     "status": "closed",
                     "generated_jd": {
                         "summary": "Data Analyst providing business insights.",
                         "responsibilities": ["Analyze data", "Create visualizations", "Generate reports"],
                         "skills": ["SQL", "Python", "Tableau", "Power BI", "Statistics"],
                         "level": "Mid"
                     },
                 },
                 {
                     "title": "Software Engineer",
                     "description": "Develop high-quality software solutions. Collaborate with cross-functional teams to deliver scalable products.",
                     "employment_type": "Full-time",
                     "experience_years": "3+",
                     "salary_range": "₹6,50,000 - ₹9,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "Java, Python, Git, Agile, Software Design",
                     "keywords": "software,java,python,development",
                     "department": "Engineering",
                     "location": "Delhi, Delhi",
                     "status": "Published",
                     "generated_jd": {
                         "summary": "Software Engineer developing high-quality solutions.",
                         "responsibilities": ["Write clean code", "Collaborate with teams", "Design systems"],
                         "skills": ["Java", "Python", "Git", "Agile", "Software Design"],
                         "level": "Senior"
                     },
                 },
                 {
                     "title": "Mobile App Developer",
                     "description": "Build innovative mobile applications for iOS and Android platforms. Work with React Native and Flutter.",
                     "employment_type": "Full-time",
                     "experience_years": "2-3",
                     "salary_range": "₹5,00,000 - ₹7,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "React Native, Flutter, iOS, Android, Mobile UI/UX",
                     "keywords": "mobile,react-native,flutter,ios,android",
                     "department": "Engineering",
                     "location": "Kolkata, West Bengal",
                     "status": "Published",
                     "generated_jd": {
                         "summary": "Mobile App Developer building cross-platform applications.",
                         "responsibilities": ["Develop mobile apps", "Build UI/UX", "Deploy to app stores"],
                         "skills": ["React Native", "Flutter", "iOS", "Android", "Mobile UI/UX"],
                         "level": "Mid"
                     },
                 },
                 {
                     "title": "QA Engineer",
                     "description": "Ensure quality and reliability of our software products through comprehensive testing and automation.",
                     "employment_type": "Full-time",
                     "experience_years": "2-3",
                     "salary_range": "₹4,00,000 - ₹6,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "Manual Testing, Automated Testing, Selenium, SDLC, Test Frameworks",
                     "keywords": "qa,testing,selenium,automation",
                     "department": "Quality Assurance",
                     "location": "Ahmedabad, Gujarat",
                     "status": "closed",
                     "generated_jd": {
                         "summary": "QA Engineer ensuring software quality.",
                         "responsibilities": ["Test applications", "Automate tests", "Report bugs"],
                         "skills": ["Manual Testing", "Automated Testing", "Selenium", "SDLC", "Test Frameworks"],
                         "level": "Mid"
                     },
                 },
                 {
                     "title": "Product Manager",
                     "description": "Lead product development from ideation to launch. Work closely with engineering, design, and business teams.",
                     "employment_type": "Full-time",
                     "experience_years": "5+",
                     "salary_range": "₹10,00,000 - ₹15,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "Product Strategy, Analytics, Agile, Leadership, Communication",
                     "keywords": "product,management,strategy,leadership",
                     "department": "Product",
                     "location": "Gurgaon, Haryana",
                     "status": "Published",
                     "generated_jd": {
                         "summary": "Product Manager leading product development.",
                         "responsibilities": ["Define product strategy", "Lead teams", "Launch products"],
                         "skills": ["Product Strategy", "Analytics", "Agile", "Leadership", "Communication"],
                         "level": "Senior"
                     },
                 },
                 {
                     "title": "Cloud Architect",
                     "description": "Design and implement cloud infrastructure solutions. Lead cloud migration and optimization initiatives.",
                     "employment_type": "Full-time",
                     "experience_years": "7+",
                     "salary_range": "₹12,00,000 - ₹18,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "AWS, Azure, GCP, Infrastructure as Code, Terraform, Docker",
                     "keywords": "cloud,aws,architecture,terraform",
                     "department": "Infrastructure",
                     "location": "Jaipur, Rajasthan",
                     "status": "Published",
                     "generated_jd": {
                         "summary": "Cloud Architect designing cloud infrastructure.",
                         "responsibilities": ["Design cloud solutions", "Migrate to cloud", "Optimize infrastructure"],
                         "skills": ["AWS", "Azure", "GCP", "Infrastructure as Code", "Terraform", "Docker"],
                         "level": "Senior"
                     },
                 },
                 {
                     "title": "Machine Learning Engineer",
                     "description": "Develop and deploy machine learning models. Work on AI-driven solutions and data science projects.",
                     "employment_type": "Full-time",
                     "experience_years": "3+",
                     "salary_range": "₹8,00,000 - ₹12,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "Python, TensorFlow, PyTorch, Data Science, Statistics",
                     "keywords": "ml,tensorflow,pytorch,datascience",
                     "department": "AI/ML",
                     "location": "Indore, Madhya Pradesh",
                     "status": "closed",
                     "generated_jd": {
                         "summary": "Machine Learning Engineer developing ML models.",
                         "responsibilities": ["Build ML models", "Deploy models", "Optimize performance"],
                         "skills": ["Python", "TensorFlow", "PyTorch", "Data Science", "Statistics"],
                         "level": "Senior"
                     },
                 },
                 {
                     "title": "Security Engineer",
                     "description": "Protect our systems and data from security threats. Implement security best practices and conduct vulnerability assessments.",
                     "employment_type": "Full-time",
                     "experience_years": "3+",
                     "salary_range": "₹7,00,000 - ₹11,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "Cybersecurity, Network Security, Compliance, Penetration Testing, Security Tools",
                     "keywords": "security,cybersecurity,compliance,pentest",
                     "department": "Security",
                     "location": "Chandigarh, Punjab",
                     "status": "Published",
                     "generated_jd": {
                         "summary": "Security Engineer protecting systems and data.",
                         "responsibilities": ["Implement security", "Conduct assessments", "Manage compliance"],
                         "skills": ["Cybersecurity", "Network Security", "Compliance", "Penetration Testing", "Security Tools"],
                         "level": "Senior"
                     },
                 },
                 {
                     "title": "Technical Writer",
                     "description": "Create clear and comprehensive technical documentation. Work with engineering teams to document APIs, processes, and user guides.",
                     "employment_type": "Full-time",
                     "experience_years": "2-3",
                     "salary_range": "₹3,50,000 - ₹5,50,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "Technical Writing, Documentation Tools, API Documentation, Markdown, English",
                     "keywords": "technical,documentation,writing,markdown",
                     "department": "Documentation",
                     "location": "Lucknow, Uttar Pradesh",
                     "status": "Published",
                     "generated_jd": {
                         "summary": "Technical Writer creating documentation.",
                         "responsibilities": ["Write documentation", "Create guides", "Document APIs"],
                         "skills": ["Technical Writing", "Documentation Tools", "API Documentation", "Markdown", "English"],
                         "level": "Mid"
                     },
                 },
                 {
                     "title": "Database Administrator",
                     "description": "Manage and optimize database systems. Ensure data integrity, performance, and security.",
                     "employment_type": "Full-time",
                     "experience_years": "2-3",
                     "salary_range": "₹5,50,000 - ₹8,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "SQL, NoSQL, Database Management, Performance Tuning, Backup Recovery",
                     "keywords": "database,sql,nosql,dba",
                     "department": "Infrastructure",
                     "location": "Nagpur, Maharashtra",
                     "status": "closed",
                     "generated_jd": {
                         "summary": "Database Administrator managing database systems.",
                         "responsibilities": ["Manage databases", "Optimize performance", "Ensure security"],
                         "skills": ["SQL", "NoSQL", "Database Management", "Performance Tuning", "Backup Recovery"],
                         "level": "Mid"
                     },
                 },
                 {
                     "title": "Blockchain Developer",
                     "description": "Develop decentralized applications and smart contracts. Work with blockchain technologies like Ethereum and Hyperledger.",
                     "employment_type": "Full-time",
                     "experience_years": "2+",
                     "salary_range": "₹9,00,000 - ₹14,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "Blockchain, Smart Contracts, Solidity, Ethereum, Cryptography",
                     "keywords": "blockchain,ethereum,solidity,web3",
                     "department": "Engineering",
                     "location": "Bhubaneswar, Odisha",
                     "status": "Published",
                     "generated_jd": {
                         "summary": "Blockchain Developer creating decentralized applications.",
                         "responsibilities": ["Develop smart contracts", "Build dApps", "Ensure security"],
                         "skills": ["Blockchain", "Smart Contracts", "Solidity", "Ethereum", "Cryptography"],
                         "level": "Senior"
                     },
                 },
                 {
                     "title": "Game Developer",
                     "description": "Create engaging gaming experiences. Work with game engines like Unity and Unreal Engine.",
                     "employment_type": "Full-time",
                     "experience_years": "2-3",
                     "salary_range": "₹4,50,000 - ₹7,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "Unity, Unreal Engine, C#, 3D Modeling, Game Design",
                     "keywords": "game,unity,unrealengine,csharp",
                     "department": "Engineering",
                     "location": "Surat, Gujarat",
                     "status": "Published",
                     "generated_jd": {
                         "summary": "Game Developer creating gaming experiences.",
                         "responsibilities": ["Develop games", "Create assets", "Optimize performance"],
                         "skills": ["Unity", "Unreal Engine", "C#", "3D Modeling", "Game Design"],
                         "level": "Mid"
                     },
                 },
                 {
                     "title": "System Administrator",
                     "description": "Maintain and support IT infrastructure. Manage servers, networks, and systems administration tasks.",
                     "employment_type": "Full-time",
                     "experience_years": "2-3",
                     "salary_range": "₹4,00,000 - ₹6,50,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "Linux, Windows Server, Networking, IT Security, System Management",
                     "keywords": "sysadmin,linux,windows,networking",
                     "department": "Infrastructure",
                     "location": "Patna, Bihar",
                     "status": "closed",
                     "generated_jd": {
                         "summary": "System Administrator managing IT infrastructure.",
                         "responsibilities": ["Manage servers", "Support users", "Ensure security"],
                         "skills": ["Linux", "Windows Server", "Networking", "IT Security", "System Management"],
                         "level": "Mid"
                     },
                 },
                 {
                     "title": "AI Research Scientist",
                     "description": "Conduct research in artificial intelligence and machine learning. Develop cutting-edge AI solutions.",
                     "employment_type": "Full-time",
                     "experience_years": "5+",
                     "salary_range": "₹15,00,000 - ₹25,00,000",
                     "education_level": "PhD",
                     "responsibilities": "",
                     "required_skills": "AI, Machine Learning, Deep Learning, Research, Python",
                     "keywords": "ai,research,deeplearning,python",
                     "department": "Research",
                     "location": "Ranchi, Jharkhand",
                     "status": "Published",
                     "generated_jd": {
                         "summary": "AI Research Scientist conducting AI research.",
                         "responsibilities": ["Conduct research", "Publish papers", "Develop solutions"],
                         "skills": ["AI", "Machine Learning", "Deep Learning", "Research", "Python"],
                         "level": "Senior"
                     },
                 },
                 {
                     "title": "Embedded Systems Engineer",
                     "description": "Design and develop embedded systems. Work with microcontrollers, IoT devices, and real-time systems.",
                     "employment_type": "Full-time",
                     "experience_years": "3+",
                     "salary_range": "₹6,00,000 - ₹9,00,000",
                     "education_level": "",
                     "responsibilities": "",
                     "required_skills": "C, C++, Microcontrollers, IoT, Real-time Systems",
                     "keywords": "embedded,iot,c,cpp,microcontroller",
                     "department": "Engineering",
                     "location": "Raipur, Chhattisgarh",
                     "status": "Published",
                     "generated_jd": {
                         "summary": "Embedded Systems Engineer designing embedded systems.",
                         "responsibilities": ["Design systems", "Develop firmware", "Optimize performance"],
                         "skills": ["C", "C++", "Microcontrollers", "IoT", "Real-time Systems"],
                         "level": "Senior"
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