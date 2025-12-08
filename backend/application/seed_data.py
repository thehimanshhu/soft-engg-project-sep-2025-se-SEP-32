import uuid
from datetime import datetime, timedelta

from flask import current_app as app
from flask_security.utils import hash_password

from .models import (
    db,
    User,
    Role,
    UserRoles,
    JobPost,
    Profile,
    Application,
    ResumeParsingData,
    AiScreeningTest,
    CandidateTestResult,
    SupportChatSession,
    SupportChatMessage,
    SupportTicket,
    HRChatSession,
    HRChatMessage,
    EmailActivityLog,
    InterviewSchedule,
)


# ============================================================
# MAIN ENTRYPOINT
# ============================================================

def create_seed_data():
    """
    Run all seeders in the correct order.
    Call this from app.py inside app.app_context().
    """
    print("\n========== STARTING FULL DATABASE SEED ==========\n")
    #db.create_all()
    print(create_initial_users_roles())
    print(seed_job_posts())
    #print(seed_profiles_for_applicants())
    #print(seed_applications_with_resumes())
    #print(seed_ai_screening_and_candidate_results())
    #print(seed_support_data())
    #print(seed_hr_chat_data())

    print("\n========== FULL DATABASE SEED COMPLETE ==========\n")
    return "Database seeded successfully."


# ============================================================
# 1. USERS + ROLES
# ============================================================

def create_initial_users_roles():
    """Creates 3 roles + 2 HR + 2 Support + 5 Applicants (idempotent-ish)."""

    datastore = app.security.datastore

    print("\n========= CREATING ROLES & USERS =========\n")

    # 1️⃣ Roles
    initial_roles = {
        "hr": "HR Manager",
        "support": "Support Staff",
        "applicant": "Job Applicant",
    }

    for role_name, role_desc in initial_roles.items():
        if not datastore.find_role(role_name):
            datastore.create_role(name=role_name, description=role_desc)
            print(f"✓ Created role: {role_name}")

    db.session.commit()

    # Helper to create user if missing
    def create_user(name, email, role_name):
        user = datastore.find_user(email=email)
        if user:
            print(f"• User exists: {email}")
            return user
        
        # As requested: password = username + @123
        username = email.split("@")[0]
        if email == "datasci.quest@gmail.com":
            username = "himanshu"
        password = f"{username}@123"

        user = datastore.create_user(
            id=uuid.uuid4(),
            name=name,
            email=email,
            password=hash_password(password),
            roles=[role_name],
        )
        db.session.commit()
        print(f"✓ Created {role_name} user → {email} / {password}")
        return user

    # 2️⃣ HR Users
    hr_users = [
        ("Himanshu Saini", "datasci.quest@gmail.com"),
        ("Dnyan W", "hrd2@example.com"),
    ]
    for name, email in hr_users:
        create_user(name, email, "hr")

    # 3️⃣ Support Users
    support_users = [
        ("Support Team", "support1@example.com"),
        ("Support User", "support2@example.com"),
    ]
    for name, email in support_users:
        create_user(name, email, "support")

    # 4️⃣ Applicants
    applicant_users = [
        ("Prasad More", "applicant1@example.com"),
        ("Shyam Gupta", "applicant2@example.com"),
        ("Rajesh Sharma", "applicant3@example.com"),
        ("Suman Patil", "applicant4@example.com"),
        ("Himanshu", "himanshusaini0825@gmail.com"),
    ]
    for name, email in applicant_users:
        create_user(name, email, "applicant")

    print("\n========= USER + ROLE SEEDING COMPLETE =========\n")
    return "Users & roles seeded."


# ============================================================
# 2. JOB POSTS
# ============================================================

def seed_job_posts():
    """Seed 12 job posts and assign them to 2 HR users."""

    hr_users = (
        User.query.join(User.roles)
        .filter(Role.name == "hr")
        .all()
    )

    if len(hr_users) < 2:
        return "Need at least 2 HR users. Run user seeder first."

    # If job posts already exist, skip seeding
    if JobPost.query.first():
        return "Job posts already exist. Skipping job seeding."

    hr1, hr2 = hr_users[0], hr_users[1]

    job_list = [

        # ---------- 1. Backend Engineer ----------
        {
            "title": "Backend Engineer",
            "description": "Develop scalable backend applications using Node.js and microservices.",
            "employment_type": "Full-time",
            "experience_years": "3+",
            "salary_range": "₹7,00,000 - ₹10,00,000",
            "education_level": "",
            "responsibilities": "",
            "required_skills": "Node.js, Express, SQL, NoSQL, AWS",
            "keywords": "backend,nodejs,express,aws",
            "department": "Engineering",
            "location": "Mumbai, Maharashtra",
            "status": "Published",
            "generated_jd": {
                "title": "Backend Engineer",
                "overview": "Join our backend team to develop scalable server-side applications. Work with Node.js, databases, and cloud services.",
                "location": "Mumbai, Maharashtra",
                "employment_type": "Full-time",
                "experience_years": "3+",
                "salary_range": "₹7,00,000 - ₹10,00,000",
                "department": "Engineering",
                "company_overview": "",
                "responsibilities": [
                    "Design scalable APIs",
                    "Work with databases",
                    "Deploy to cloud services",
                    "Implement microservices",
                    "Optimize database queries",
                ],
                "core_qualifications": [
                    "Node.js",
                    "Express",
                    "SQL",
                    "NoSQL",
                    "AWS",
                    "REST APIs",
                ],
                "tech_stack": ["Node.js", "Express", "AWS", "Docker"],
                "benefits": ["Health Insurance", "Learning Budget", "Remote Work"],
                "why_join": "Build scalable solutions and work with cutting-edge backend technologies.",
            },
        },

        # ---------- 2. Senior Backend Engineer ----------
        {
            "title": "Senior Backend Engineer",
            "description": "Lead backend development using Python and Flask.",
            "employment_type": "Full-time",
            "experience_years": "5+",
            "salary_range": "₹12,00,000 - ₹18,00,000",
            "education_level": "",
            "responsibilities": "",
            "required_skills": "Python, Flask, PostgreSQL, Redis",
            "keywords": "backend,python,flask,postgresql",
            "department": "Engineering",
            "location": "Remote",
            "status": "Published",
            "generated_jd": {
                "title": "Senior Backend Engineer",
                "overview": "Lead scalable backend architecture with Python and microservices.",
                "location": "Remote",
                "employment_type": "Full-time",
                "experience_years": "5+",
                "salary_range": "₹12,00,000 - ₹18,00,000",
                "department": "Engineering",
                "company_overview": "",
                "responsibilities": [
                    "Architect backend systems",
                    "Implement microservices",
                    "Optimize DB performance",
                    "Mentor junior developers",
                    "Design REST APIs",
                ],
                "core_qualifications": ["Python", "Flask", "PostgreSQL", "Docker"],
                "tech_stack": ["Python", "Flask", "Docker", "PostgreSQL"],
                "benefits": ["Remote Work", "Insurance", "Upskilling Budget"],
                "why_join": "Lead backend decisions in a fast-growing engineering team.",
            },
        },

        # ---------- 3. Frontend Developer ----------
        {
            "title": "Frontend Developer",
            "description": "Build responsive UIs using Vue.js.",
            "employment_type": "Full-time",
            "experience_years": "2+",
            "salary_range": "₹6,00,000 - ₹8,00,000",
            "education_level": "",
            "responsibilities": "",
            "required_skills": "Vue.js, JavaScript, HTML, CSS",
            "keywords": "frontend,vue,javascript,web",
            "department": "Engineering",
            "location": "Bangalore, Karnataka",
            "status": "Published",
            "generated_jd": {
                "title": "Frontend Developer",
                "overview": "Build dynamic UIs using modern frontend frameworks.",
                "location": "Bangalore, Karnataka",
                "employment_type": "Full-time",
                "experience_years": "2+",
                "salary_range": "₹6,00,000 - ₹8,00,000",
                "department": "Engineering",
                "company_overview": "",
                "responsibilities": [
                    "Develop frontend components",
                    "Integrate APIs",
                    "Improve UI performance",
                    "Write reusable Vue components",
                    "Participate in UI/UX discussions",
                ],
                "core_qualifications": ["Vue.js", "JavaScript", "HTML", "CSS"],
                "tech_stack": ["Vue.js", "Tailwind", "Vite"],
                "benefits": ["Flexible Hours", "Training Programs"],
                "why_join": "Work on modern UI frameworks and shape user experiences.",
            },
        },

        # ---------- 4. Full Stack Developer ----------
        {
            "title": "Full Stack Developer",
            "description": "Develop frontend and backend using React & Node.js.",
            "employment_type": "Full-time",
            "experience_years": "2-4",
            "salary_range": "₹5,50,000 - ₹7,50,000",
            "education_level": "",
            "responsibilities": "",
            "required_skills": "React, Node.js, MongoDB",
            "keywords": "fullstack,mern,react,nodejs",
            "department": "Engineering",
            "location": "Pune, Maharashtra",
            "status": "Published",
            "generated_jd": {
                "title": "Full Stack Developer",
                "overview": "Design and build scalable MERN applications.",
                "location": "Pune, Maharashtra",
                "employment_type": "Full-time",
                "experience_yearyrs": "2-4",
                "salary_range": "₹5,50,000 - ₹7,50,000",
                "department": "Engineering",
                "company_overview": "",
                "responsibilities": [
                    "Build frontend UI in React",
                    "Develop backend services in Node.js",
                    "Work with MongoDB",
                    "Write unit tests",
                    "Deploy full-stack applications",
                ],
                "core_qualifications": ["React", "Node.js", "MongoDB"],
                "tech_stack": ["React", "Node.js", "MongoDB", "Express"],
                "benefits": ["Remote Option", "Growth Opportunities"],
                "why_join": "Work on true full-stack applications and grow fast.",
            },
        },

        # ---------- 5. DevOps Engineer ----------
        {
            "title": "DevOps Engineer",
            "description": "Manage CI/CD, cloud infra & automation.",
            "employment_type": "Full-time",
            "experience_years": "3+",
            "salary_range": "₹8,00,000 - ₹12,00,000",
            "education_level": "",
            "responsibilities": "",
            "required_skills": "Docker, Kubernetes, AWS",
            "keywords": "devops,docker,kubernetes,aws",
            "department": "Infrastructure",
            "location": "Hyderabad, Telangana",
            "status": "Published",
            "generated_jd": {
                "title": "DevOps Engineer",
                "overview": "Automate deployments and manage cloud systems.",
                "location": "Hyderabad, Telangana",
                "employment_type": "Full-time",
                "experience_years": "3+",
                "salary_range": "₹8,00,000 - ₹12,00,000",
                "department": "Infrastructure",
                "company_overview": "",
                "responsibilities": [
                    "Maintain CI/CD pipelines",
                    "Manage Kubernetes clusters",
                    "Automate cloud deployments",
                    "Monitor infra health",
                    "Ensure scalability",
                ],
                "core_qualifications": ["Docker", "Kubernetes", "AWS"],
                "tech_stack": ["AWS", "Terraform", "Docker", "Kubernetes"],
                "benefits": ["Learning Budget", "Hybrid Work"],
                "why_join": "Join a high-performance DevOps culture.",
            },
        },

        # ---------- 6. UI/UX Designer ----------
        {
            "title": "UI/UX Designer",
            "description": "Design modern user experiences for apps and web.",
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
                "title": "UI/UX Designer",
                "overview": "Create intuitive digital experiences.",
                "location": "Noida, Uttar Pradesh",
                "employment_type": "Full-time",
                "experience_years": "2-4",
                "salary_range": "₹4,50,000 - ₹6,50,000",
                "department": "Design",
                "company_overview": "",
                "responsibilities": [
                    "Create wireframes",
                    "Develop design systems",
                    "Work closely with developers",
                    "Conduct usability research",
                    "Optimize UI flows",
                ],
                "core_qualifications": ["Figma", "User Research", "Prototyping"],
                "tech_stack": ["Figma", "Adobe XD"],
                "benefits": ["Design Tools Budget", "Health Insurance"],
                "why_join": "Work on diverse design projects that impact thousands of users.",
            },
        },

        # ---------- 7. Data Analyst ----------
        {
            "title": "Data Analyst",
            "description": "Analyze data and create dashboards.",
            "employment_type": "Full-time",
            "experience_years": "2-3",
            "salary_range": "₹4,00,000 - ₹6,00,000",
            "education_level": "",
            "responsibilities": "",
            "required_skills": "SQL, Python, Tableau, Power BI, Statistics",
            "keywords": "data,analytics,sql,tableau",
            "department": "Analytics",
            "location": "Chennai, Tamil Nadu",
            "status": "Published",
            "generated_jd": {
                "title": "Data Analyst",
                "overview": "Turn raw data into business insights.",
                "location": "Chennai, Tamil Nadu",
                "employment_type": "Full-time",
                "experience_years": "2-3",
                "salary_range": "₹4,00,000 - ₹6,00,000",
                "department": "Analytics",
                "company_overview": "",
                "responsibilities": [
                    "Analyze datasets",
                    "Prepare reports",
                    "Create dashboards",
                    "Support business teams",
                    "Monitor KPIs",
                ],
                "core_qualifications": ["SQL", "Python", "Tableau"],
                "tech_stack": ["SQL", "Python", "Tableau", "Power BI"],
                "benefits": ["Health Insurance", "Flexible Hours", "Learning Opportunities"],
                "why_join": "Work closely with business stakeholders and decision-makers.",
            },
        },

        # ---------- 8. Machine Learning Engineer ----------
        {
            "title": "Machine Learning Engineer",
            "description": "Build and deploy machine learning models.",
            "employment_type": "Full-time",
            "experience_years": "3+",
            "salary_range": "₹8,00,000 - ₹12,00,000",
            "education_level": "",
            "responsibilities": "",
            "required_skills": "Python, TensorFlow, PyTorch, Data Science, Statistics",
            "keywords": "ml,tensorflow,pytorch,datascience",
            "department": "AI/ML",
            "location": "Indore, Madhya Pradesh",
            "status": "Published",
            "generated_jd": {
                "title": "Machine Learning Engineer",
                "overview": "Develop production-ready ML systems.",
                "location": "Indore, Madhya Pradesh",
                "employment_type": "Full-time",
                "experience_years": "3+",
                "salary_range": "₹8,00,000 - ₹12,00,000",
                "department": "AI/ML",
                "company_overview": "",
                "responsibilities": [
                    "Build ML models",
                    "Preprocess data",
                    "Deploy ML pipelines",
                    "Evaluate model performance",
                    "Collaborate with engineering teams",
                ],
                "core_qualifications": ["Python", "TensorFlow", "PyTorch"],
                "tech_stack": ["Python", "TensorFlow", "PyTorch", "Scikit-learn"],
                "benefits": ["Health Insurance", "Learning Budget", "Remote Work"],
                "why_join": "Work on real-world ML applications with an experienced AI team.",
            },
        },

        # ---------- 9. Cloud Architect ----------
        {
            "title": "Cloud Architect",
            "description": "Design scalable cloud infrastructure.",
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
                "title": "Cloud Architect",
                "overview": "Lead cloud modernization and infrastructure scaling.",
                "location": "Jaipur, Rajasthan",
                "employment_type": "Full-time",
                "experience_years": "7+",
                "salary_range": "₹12,00,000 - ₹18,00,000",
                "department": "Infrastructure",
                "company_overview": "",
                "responsibilities": [
                    "Design cloud architecture",
                    "Oversee infra automation",
                    "Ensure compliance",
                    "Guide DevOps engineers",
                    "Scale cloud infrastructure",
                ],
                "core_qualifications": ["AWS", "Terraform", "Kubernetes"],
                "tech_stack": ["AWS", "Terraform", "Docker"],
                "benefits": ["Stock Options", "Remote Work"],
                "why_join": "Work on enterprise cloud solutions and influence architecture decisions.",
            },
        },

        # ---------- 10. Software Engineer ----------
        {
            "title": "Software Engineer",
            "description": "Develop backend services using Java/Python.",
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
                "title": "Software Engineer",
                "overview": "Develop scalable features across backend systems.",
                "location": "Delhi, Delhi",
                "employment_type": "Full-time",
                "experience_years": "3+",
                "salary_range": "₹6,50,000 - ₹9,00,000",
                "department": "Engineering",
                "company_overview": "",
                "responsibilities": [
                    "Develop backend features",
                    "Maintain code quality",
                    "Improve performance",
                    "Collaborate with teams",
                    "Fix production issues",
                ],
                "core_qualifications": ["Java", "Python", "Git"],
                "tech_stack": ["Java", "Python", "Git", "Docker"],
                "benefits": ["Hybrid Work", "Insurance"],
                "why_join": "Work on mission-critical backend applications.",
            },
        },

        # ---------- 11. Technical Writer ----------
        {
            "title": "Technical Writer",
            "description": "Create high-quality technical documentation.",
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
                "title": "Technical Writer",
                "overview": "Write clear, concise technical content.",
                "location": "Lucknow, Uttar Pradesh",
                "employment_type": "Full-time",
                "experience_years": "2-3",
                "salary_range": "₹3,50,000 - ₹5,50,000",
                "department": "Documentation",
                "company_overview": "",
                "responsibilities": [
                    "Write API documentation",
                    "Maintain internal wikis",
                    "Prepare product guides",
                    "Collaborate with engineering",
                    "Standardize writing structure",
                ],
                "core_qualifications": ["Technical Writing", "Markdown"],
                "tech_stack": ["Markdown", "Sphinx", "Confluence"],
                "benefits": ["Flexible Hours", "Learning Budget"],
                "why_join": "Help create documentation used by thousands of developers.",
            },
        },

        # ---------- 12. Mobile App Developer ----------
        {
            "title": "Mobile App Developer",
            "description": "Build mobile apps using React Native & Flutter.",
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
                "title": "Mobile App Developer",
                "overview": "Build and maintain high-quality apps.",
                "location": "Kolkata, West Bengal",
                "employment_type": "Full-time",
                "experience_years": "2-3",
                "salary_range": "₹5,00,000 - ₹7,00,000",
                "department": "Engineering",
                "company_overview": "",
                "responsibilities": [
                    "Build mobile UIs",
                    "Integrate APIs",
                    "Fix bugs and crashes",
                    "Optimize performance",
                    "Publish to app stores",
                ],
                "core_qualifications": ["React Native", "Flutter"],
                "tech_stack": ["React Native", "Flutter", "Firebase"],
                "benefits": ["Remote Work", "Learning Budget"],
                "why_join": "Create apps used by thousands of active users.",
            },
        },
    ]

    for index, job in enumerate(job_list):

        entry = JobPost(
            id=uuid.uuid4(),
            hr_manager_id=hr1.id,
            **job,
        )
        db.session.add(entry)

    db.session.commit()
    return "Job posts seeded (12)."


# ============================================================
# 3. PROFILES FOR APPLICANTS
# ============================================================

def seed_profiles_for_applicants():
    """Create profiles for 5 applicants matching job posts."""

    applicants = (
        User.query
        .join(User.roles)
        .filter(Role.name == "applicant")
        .outerjoin(Profile, Profile.user_id == User.id)
        .filter(Profile.id.is_(None))
        .limit(5)
        .all()
    )
    if len(applicants) < 5:
        return "Need 5 applicant users. Run user-role seeder first."

    a1, a2, a3, a4, a5 = applicants[:5]

    profiles_data = [

        # Applicant 1 – Backend Engineer
        {
            "user_id": a1.id,
            "personal_info": {
                "full_name": a1.name,
                "location": "Mumbai, India",
                "experience_years": 3,
            },
            "education": [
                {
                    "degree": "B.Tech in Computer Science",
                    "institution": "IIT Bombay",
                    "year": 2020,
                }
            ],
            "skills": [
                {"name": "Node.js", "level": "Advanced"},
                {"name": "Express", "level": "Advanced"},
                {"name": "SQL", "level": "Intermediate"},
                {"name": "AWS", "level": "Intermediate"},
                {"name": "Docker", "level": "Intermediate"},
            ],
            "professional_experience": [
                {
                    "title": "Backend Developer",
                    "company": "TechNova",
                    "years": "2020-2023",
                    "responsibilities": [
                        "Developed microservices",
                        "Optimized backend APIs",
                        "Worked on AWS deployments",
                    ],
                }
            ],
            "projects": [
                {
                    "name": "Scalable API Platform",
                    "description": "Designed microservice-based API layer handling 50K req/day.",
                }
            ],
            "achievements": ["Improved API latency by 35%"],
            "professional_summary": "Backend engineer experienced in Node.js & AWS.",
            "resume_storage_path": None,
        },

        # Applicant 2 – Frontend/UX
        {
            "user_id": a2.id,
            "personal_info": {
                "full_name": a2.name,
                "location": "Bangalore, India",
                "experience_years": 2,
            },
            "education": [
                {
                    "degree": "B.Sc. in Computer Applications",
                    "institution": "Christ University",
                    "year": 2021,
                }
            ],
            "skills": [
                {"name": "Vue.js", "level": "Advanced"},
                {"name": "JavaScript", "level": "Advanced"},
                {"name": "HTML/CSS", "level": "Advanced"},
                {"name": "Tailwind CSS", "level": "Intermediate"},
                {"name": "Figma", "level": "Intermediate"},
            ],
            "professional_experience": [
                {
                    "title": "Frontend Developer",
                    "company": "PixelSoft",
                    "years": "2021-2023",
                    "responsibilities": [
                        "Built responsive UI components",
                        "Integrated REST APIs",
                        "Optimized frontend performance",
                    ],
                }
            ],
            "projects": [
                {
                    "name": "Admin Dashboard UI",
                    "description": "Built a full dashboard in Vue 3 + Tailwind.",
                }
            ],
            "achievements": ["Reduced page load time by 45%"],
            "professional_summary": "Frontend developer skilled in Vue.js & UI engineering.",
            "resume_storage_path": None,
        },

        # Applicant 3 – Full Stack
        {
            "user_id": a3.id,
            "personal_info": {
                "full_name": a3.name,
                "location": "Pune, India",
                "experience_years": 3,
            },
            "education": [
                {
                    "degree": "B.Tech IT",
                    "institution": "VIT Pune",
                    "year": 2019,
                }
            ],
            "skills": [
                {"name": "React", "level": "Advanced"},
                {"name": "Node.js", "level": "Intermediate"},
                {"name": "MongoDB", "level": "Intermediate"},
                {"name": "Python", "level": "Intermediate"},
                {"name": "Git", "level": "Advanced"},
            ],
            "professional_experience": [
                {
                    "title": "Full Stack Developer",
                    "company": "DevWorks",
                    "years": "2019-2023",
                    "responsibilities": [
                        "Built MERN stack web applications",
                        "Integrated backend services",
                        "Implemented CI/CD pipelines",
                    ],
                }
            ],
            "projects": [
                {
                    "name": "E-Commerce Platform",
                    "description": "MERN stack project serving 10K+ users.",
                }
            ],
            "achievements": ["Improved checkout flow performance by 50%"],
            "professional_summary": "Full stack engineer experienced across React, Node, Python.",
            "resume_storage_path": None,
        },

        # Applicant 4 – DevOps
        {
            "user_id": a4.id,
            "personal_info": {
                "full_name": a4.name,
                "location": "Hyderabad, India",
                "experience_years": 3,
            },
            "education": [
                {
                    "degree": "B.Tech in Electronics",
                    "institution": "JNTU Hyderabad",
                    "year": 2018,
                }
            ],
            "skills": [
                {"name": "Docker", "level": "Advanced"},
                {"name": "Kubernetes", "level": "Intermediate"},
                {"name": "AWS", "level": "Intermediate"},
                {"name": "Linux", "level": "Advanced"},
                {"name": "Terraform", "level": "Intermediate"},
            ],
            "professional_experience": [
                {
                    "title": "DevOps Engineer",
                    "company": "CloudOpsHub",
                    "years": "2019-2023",
                    "responsibilities": [
                        "Managed CI/CD pipelines",
                        "Configured Docker + Kubernetes clusters",
                        "Implemented cloud automation",
                    ],
                }
            ],
            "projects": [
                {
                    "name": "CI/CD Pipeline Automation",
                    "description": "Automated pipeline reducing deployment effort by 60%.",
                }
            ],
            "achievements": ["Reduced infra cost by 25%"],
            "professional_summary": "DevOps engineer with strong cloud and automation background.",
            "resume_storage_path": None,
        },

        # Applicant 5 – Data / ML
        {
            "user_id": a5.id,
            "personal_info": {
                "full_name": a5.name,
                "location": "Chennai, India",
                "experience_years": 2,
            },
            "education": [
                {
                    "degree": "B.Tech in AI & DS",
                    "institution": "SRM University",
                    "year": 2022,
                }
            ],
            "skills": [
                {"name": "Python", "level": "Advanced"},
                {"name": "SQL", "level": "Advanced"},
                {"name": "Tableau", "level": "Intermediate"},
                {"name": "TensorFlow", "level": "Intermediate"},
                {"name": "Pandas", "level": "Advanced"},
            ],
            "professional_experience": [
                {
                    "title": "Data Analyst Intern",
                    "company": "DataNova",
                    "years": "2022-2023",
                    "responsibilities": [
                        "Analyzed customer datasets",
                        "Built dashboards",
                        "Developed ML prototypes",
                    ],
                }
            ],
            "projects": [
                {
                    "name": "Sales Forecasting Model",
                    "description": "Built ML model improving predictions by 18%.",
                }
            ],
            "achievements": ["Awarded Best Intern 2023"],
            "professional_summary": "Data analyst & emerging ML engineer with strong Python skills.",
            "resume_storage_path": None,
        },
    ]

    for profile in profiles_data:
        p = Profile(id=uuid.uuid4(), **profile)
        db.session.add(p)

    db.session.commit()
    return "Profiles for 5 applicants created successfully."


# ============================================================
# 4. APPLICATIONS + RESUME PARSING
# ============================================================

def seed_applications_with_resumes():
    """Creates Applications and ResumeParsingData at the same time for 5 applicants."""

    applicants = (
        User.query.join(User.roles)
        .filter(Role.name == "applicant")
        .limit(5)
        .all()
    )

    jobs = JobPost.query.all()
    if not jobs:
        return "No jobs found — seed job posts first."

    total_app_created = 0
    total_resume_created = 0

    for idx, applicant in enumerate(applicants):

        # Pick two job posts based on index
        job1 = jobs[idx % len(jobs)]
        job2 = jobs[(idx + 5) % len(jobs)]

        for job in (job1, job2):

            # Prevent duplicates
            existing_app = Application.query.filter_by(
                applicant_id=applicant.id,
                job_id=job.id,
            ).first()

            if existing_app:
                continue

            app_obj = Application(
                id=uuid.uuid4(),
                applicant_id=applicant.id,
                job_id=job.id,
                status="Applied"
            )

            db.session.add(app_obj)
            db.session.flush()  # ensures app_obj.id exists

            total_app_created += 1

            # Build unique resume parsing JSON
            profile = Profile.query.filter_by(user_id=applicant.id).first()

            full_name = (
                profile.personal_info.get("full_name")
                if (profile and profile.personal_info)
                else applicant.name
            )

            email = (
                profile.personal_info.get("email")
                if (profile and profile.personal_info)
                else applicant.email
            )

            skills = profile.skills if (profile and profile.skills) else ["Python", "Flask"]
            exp = profile.professional_experience if (profile and profile.professional_experience) else []
            edu = profile.education if (profile and profile.education) else []
            summary = (
                profile.professional_summary
                if (profile and profile.professional_summary)
                else "Motivated professional."
            )

            # Normalize skills to list of strings
            if skills and isinstance(skills[0], dict):
                skills = [skill.get("name", "") for skill in skills]

            # Determine latest role and company safely
            if exp and isinstance(exp[0], dict):
                latest_company = (
                    exp[0].get("company")
                    or exp[0].get("organisation")
                    or exp[0].get("employer")
                    or "Tech Corp"
                )

                latest_role = (
                    exp[0].get("title")
                    or exp[0].get("position")
                    or exp[0].get("role")
                    or "Software Engineer"
                )
            else:
                latest_company = "Tech Corp"
                latest_role = "Software Engineer"

            resume_json = {
                "parsing_audit": {
                    "model_version": "profile-json + gemini-2.5-flash",
                    "parsing_status": "Success",
                    "parsed_at": datetime.utcnow().isoformat() + "Z",
                    "error_log": None,
                    "processing_time_ms": 2000 + (app_obj.id.int % 800),
                },
                "extraction_summary": {
                    "total_experience_years": len(exp) * 2,
                    "latest_role": latest_role,
                    "latest_company": latest_company,
                    "is_prefill_successful": True,
                    "red_flags": [],
                    "ai_tags": skills,
                },
                "structured_data": {
                    "contact_info": {
                        "name": full_name,
                        "email": email,
                        "phone": "+91-90000-00000",
                    },
                    "skills": skills,
                    "education_history": edu,
                    "work_experience": exp,
                    "projects": profile.projects if (profile and profile.projects) else [],
                    "achievements": profile.achievements if (profile and profile.achievements) else [],
                    "professional_summary": summary,
                },
                "ai_assessment": {
                    "ai_summary": (
                        f"{full_name} has demonstrated strong skills in "
                        f"{', '.join(skills[:4])}. Experience includes {latest_role} at {latest_company}."
                    ),
                    # 0–100 scoring
                    "overall_fit_score": round(min(1.0, 0.5 + len(skills) * 0.05) * 100),
                    "match_breakdown": {
                        "skills_overlap_score": round(min(1.0, len(skills) * 0.08) * 100),
                        "education_level_score": 100 if edu else 50,
                        "experience_relevance_score": 80 if exp else 30,
                        "projects_relevance_score": 70,
                        "total_calculated_score": round(
                            min(1.0, 0.5 + len(skills) * 0.05) * 100
                        ),
                    },
                },
            }

            resume = ResumeParsingData(
                id=uuid.uuid4(),
                application_id=app_obj.id,
                ai_output_structured=resume_json,
            )

            db.session.add(resume)
            total_resume_created += 1
            applicant.ai_score = resume_json["ai_assessment"]["overall_fit_score"]

    db.session.commit()

    return f"Created {total_app_created} applications and {total_resume_created} resume parsing records."


# ============================================================
# 5. AI SCREENING TESTS + CANDIDATE RESULTS
# ============================================================

def seed_ai_screening_and_candidate_results():
    """
    1. Create AiScreeningTest for jobs that have applications (if missing).
    2. For 2 applicants only:
        - Create CandidateTestResult
        - Set application.status = 'ScreeningScheduled'
    """

    # 1️⃣ Ensure screening tests exist for jobs that have applications
    job_ids = (
        db.session.query(JobPost.id)
        .join(Application, Application.job_id == JobPost.id)
        .distinct()
        .all()
    )

    job_ids = [jid[0] for jid in job_ids]

    jobs_with_apps = JobPost.query.filter(JobPost.id.in_(job_ids)).all()

    ai_tests_created = 0
    for job in jobs_with_apps:
        if not job.aiscreeningtest:
            test = AiScreeningTest(
                id=uuid.uuid4(),
                name=f"{job.title} AI Screening Test",
                description=f"AI-driven initial screening for {job.title}.",
                duration_minutes=15,
                job_post_id=job.id,
            )
            db.session.add(test)
            ai_tests_created += 1

    db.session.flush()  # ensure AiScreeningTest IDs are available

    # 2️⃣ Pick 2 applications from applicants
    applications = (
        Application.query
        .join(User, Application.applicant_id == User.id)
        .join(User.roles)
        .filter(Role.name == "applicant")
        .order_by(Application.application_date.asc())
        .all()
    )

    if not applications:
        return "No applications found for applicants — seed applications first."

    selected_applications = []
    seen_applicants = set()

    for app_obj in applications:
        if app_obj.applicant_id in seen_applicants:
            continue
        selected_applications.append(app_obj)
        seen_applicants.add(app_obj.applicant_id)
        if len(selected_applications) == 2:
            break

    if not selected_applications:
        return "No suitable applications found to schedule screening."

    candidate_results_created = 0

    for app_obj in selected_applications:
        # If result already exists, just ensure status
        existing_ctr = CandidateTestResult.query.filter_by(
            application_id=app_obj.id
        ).first()
        if existing_ctr:
            app_obj.status = "ScreeningScheduled"
            continue

        ai_test = AiScreeningTest.query.filter_by(job_post_id=app_obj.job_id).first()
        if not ai_test:
            ai_test = AiScreeningTest(
                id=uuid.uuid4(),
                name="General AI Screening Test",
                description="Auto-generated screening test.",
                duration_minutes=15,
                job_post_id=app_obj.job_id,
            )
            db.session.add(ai_test)
            db.session.flush()

        scheduled_at = datetime.utcnow()
        expiry_date = scheduled_at + timedelta(days=7)

        candidate_result = CandidateTestResult(
            id=uuid.uuid4(),
            status="Scheduled",
            scheduled_at=scheduled_at,
            expiry_date=expiry_date,
            application_id=app_obj.id,
            test_id=ai_test.id,
        )

        db.session.add(candidate_result)

        app_obj.status = "ScreeningScheduled"
        candidate_results_created += 1

    db.session.commit()

    return (
        f"AiScreeningTest created for {ai_tests_created} job(s). "
        f"Scheduled screening and created CandidateTestResult for {candidate_results_created} application(s)."
    )


# ============================================================
# 6. SUPPORT CHAT + TICKETS
# ============================================================

def seed_support_data():
    """
    Creates:
      - 5 SupportChatSessions (distributed across support users)
      - 5 SupportTickets (1 per session)
      - 4 conversation messages per session
    """

    support_users = (
        User.query.join(User.roles)
        .filter(Role.name == "support")
        .all()
    )

    if not support_users:
        return "No support users found. Seed users first."

    existing_count = SupportChatSession.query.count()
    if existing_count >= 5:
        return "Support sessions already seeded (5 found)."

    sessions_to_create = 5 - existing_count

    created_sessions = 0
    created_tickets = 0
    created_messages = 0

    conversation_template = [
        {
            "sender": "user",
            "message": "Hello, I need help with my account.",
            "ai_sentiment": "neutral",
        },
        {
            "sender": "support",
            "message": "Sure, can you describe your issue?",
            "ai_sentiment": "positive",
        },
        {
            "sender": "user",
            "message": "My application keeps failing to submit.",
            "ai_sentiment": "negative",
        },
        {
            "sender": "support",
            "message": "Thank you, we are checking this. Please try again shortly.",
            "ai_sentiment": "positive",
        },
    ]

    for i in range(sessions_to_create):
        support_user = support_users[i % len(support_users)]

        session = SupportChatSession(
            id=uuid.uuid4(),
            user_id=support_user.id,
            status="Active",
        )
        db.session.add(session)
        db.session.flush()
        created_sessions += 1

        ticket = SupportTicket(
            id=uuid.uuid4(),
            session_id=session.id,
            subject=f"Support Request #{existing_count + i + 1}",
            description="User is facing issues and needs support assistance.",
            status="Open",
            ai_category="Technical Issue",
            ai_priority="Medium",
            reply_history=[],
            user_id=support_user.id,
        )
        db.session.add(ticket)
        created_tickets += 1

        for msg in conversation_template:
            message_obj = SupportChatMessage(
                id=uuid.uuid4(),
                session_id=session.id,
                message_text=msg["message"],
                sender=msg["sender"],
                ai_sentiment=msg["ai_sentiment"],
            )
            db.session.add(message_obj)
            created_messages += 1

    db.session.commit()

    return (
        f"Support seed completed: {created_sessions} sessions, "
        f"{created_tickets} tickets, {created_messages} messages created."
    )


# ============================================================
# 7. HR CHAT + EMAIL + INTERVIEW SCHEDULE
# ============================================================

def seed_hr_chat_data():
    """
    Creates:
      - 5 HRChatSessions (distributed across HR users)
      - 4 HRChatMessages per session
      - 1 EmailActivityLog per session
      - 1 InterviewSchedule per session (if an applicant exists)
    """

    hr_users = (
        User.query.join(User.roles)
        .filter(Role.name == "hr")
        .all()
    )
    if not hr_users:
        return "No HR users found. Seed roles/users first."

    job_posts = JobPost.query.limit(5).all()
    if not job_posts:
        return "No job posts found. Seed job posts first."

    applicants = (
        User.query.join(User.roles)
        .filter(Role.name == "applicant")
        .all()
    )
    applications = Application.query.all()

    existing_count = HRChatSession.query.count()
    if existing_count >= 5:
        return "HR chat sessions are already fully seeded (5 exist)."

    sessions_to_create = 5 - existing_count

    created_sessions = 0
    created_messages = 0
    created_emails = 0
    created_schedules = 0

    chat_script = [
        {"sender": "HR", "message": "Hello! I noticed your application and wanted to discuss the process."},
        {"sender": "AI", "message": "Sure, I can help with candidate evaluation. Should I schedule an interview?"},
        {"sender": "HR", "message": "Yes, please suggest an interview time and notify the candidate."},
        {"sender": "AI", "message": "Interview scheduled successfully and email sent."},
    ]

    for i in range(sessions_to_create):
        hr_user = hr_users[i % len(hr_users)]
        job_post = job_posts[i % len(job_posts)]

        session = HRChatSession(
            id=uuid.uuid4(),
            hr_user_id=hr_user.id,
            job_post_id=job_post.id,
            status="Active",
        )
        db.session.add(session)
        db.session.flush()
        created_sessions += 1

        # Messages
        for script in chat_script:
            msg = HRChatMessage(
                id=uuid.uuid4(),
                session_id=session.id,
                sender=script["sender"],
                message_text=script["message"],
                meta_data={
                    "intent": "hr_chat",
                    "timestamp": datetime.utcnow().isoformat(),
                },
            )
            db.session.add(msg)
            created_messages += 1

        # Email log
        applicant = applicants[i % len(applicants)] if applicants else None
        recipient_email = applicant.email if applicant else "candidate@example.com"

        email_log = EmailActivityLog(
            id=uuid.uuid4(),
            session_id=session.id,
            job_post_id=job_post.id,
            hr_user_id=hr_user.id,
            applicant_id=applicant.id if applicant else None,
            recipient_email=recipient_email,
            email_subject=f"Interview Scheduling for {job_post.title}",
            email_body="Dear Candidate, your interview has been scheduled. Please check details inside portal.",
            email_status="Sent",
            reason="Automated scheduling workflow",
            email_thread_id=str(uuid.uuid4()),
        )
        db.session.add(email_log)
        created_emails += 1

        # Interview schedule (if applications exist)
        if applications:
            application = applications[i % len(applications)]

            start_time = datetime.utcnow() + timedelta(days=2)
            end_time = start_time + timedelta(minutes=45)

            schedule = InterviewSchedule(
                id=uuid.uuid4(),
                session_id=session.id,
                job_post_id=application.job_id,
                application_id=application.id,
                google_event_id=str(uuid.uuid4()),
                google_event_title=f"{job_post.title} Interview",
                google_event_description="Automated scheduled interview.",
                start_time=start_time,
                end_time=end_time,
                timezone="Asia/Kolkata",
                meet_link="https://meet.google.com/xyz-interview",
                scheduled_at=datetime.utcnow(),
                duration_minutes=45,
                attendees_emails=[hr_user.email, application.applicant.email],
            )
            db.session.add(schedule)
            created_schedules += 1

    db.session.commit()

    return (
        f"HR Chat seeding completed: "
        f"{created_sessions} sessions, "
        f"{created_messages} messages, "
        f"{created_emails} emails, "
        f"{created_schedules} interview schedules created."
    )
