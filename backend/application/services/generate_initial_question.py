import os, json
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

def generate_initial_question(job_data, resume_data):
    """
    Generate a short initial HR screening question.
    Returns a single concise question string.
    """

    # -----------------------------
    # SAFE RESUME EXTRACTION
    # -----------------------------
    extraction = resume_data.get("extraction_summary", {}) if isinstance(resume_data, dict) else {}
    total_exp = extraction.get("total_experience_years")
    latest_role = extraction.get("latest_role", "")
    latest_company = extraction.get("latest_company", "")
    ai_tags = extraction.get("ai_tags", [])

    # -----------------------------
    # SAFE JOB DATA EXTRACTION
    # -----------------------------
    job_title = ""
    if isinstance(job_data, dict):
        job_title = (
            job_data.get("Position", {}).get("Job_Title")
            or job_data.get("Job_Title")
            or job_data.get("Role_Overview")
            or ""
        )
        required_skills = (
            job_data.get("Skills_Required")
            or job_data.get("skills_required")
            or job_data.get("Skills")
            or []
        )
    else:
        required_skills = []

    # -----------------------------
    # NEW HR-SCREENING PROMPT
    # -----------------------------
    prompt = f"""
You are an HR screening assistant.

Ask simple, short, screening-level questions.
Do NOT ask deep technical questions.
Max difficulty: basic competence, communication, and experience relevance.

Given:
Job: {job_data}
Resume Summary: {resume_data}

Already asked:
None (this is the first question)

Candidate answers:
None (first question)

Now generate ONE new question that:
- Is 1 sentence
- Is HR-friendly
- Is relevant to job fit
- Not repetitive
- Not too deep
- Evaluates communication, attitude, or basic experience relevance

Return ONLY the question text, no quotes, no extra lines.
""".strip()

    # -----------------------------
    # CALL GEMINI
    # -----------------------------
    try:
        resp = llm.invoke(prompt)
        raw = getattr(resp, "content", None) or str(resp)
        question = raw.strip().splitlines()[0].strip()

        if question.startswith('"') and question.endswith('"'):
            question = question[1:-1].strip()

        return question

    except Exception:
        # FALLBACK: simple HR opener
        if latest_role and total_exp:
            return f"Can you briefly describe your experience as {latest_role} with about {int(total_exp)} years overall?"
        elif latest_role:
            return f"Can you briefly describe your experience as {latest_role}?"
        return "Can you give a quick overview of your background relevant to this role?"
