import os, json
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

def generate_followup_question(job_data, resume_data, previous_question, previous_answer, scoring):
    """
    Generate a single HR-friendly follow-up question that:
    - Builds lightly on the candidate's previous answer
    - Stays screening-level (no deep technical probing)
    - Focuses on communication, attitude, teamwork, ownership, problem approach
    - Is relevant to job fit and non-repetitive
    """

    # Extract concise resume signals (safe)
    extraction = resume_data.get("extraction_summary", {}) if isinstance(resume_data, dict) else {}
    total_exp = extraction.get("total_experience_years", None)
    latest_role = extraction.get("latest_role", "")

    structured = resume_data.get("structured_data", {}) if isinstance(resume_data, dict) else {}
    skills_list = []
    if structured.get("skills"):
        skills_list = [s.get("name") for s in structured.get("skills", []) if isinstance(s, dict)]

    # Pull job data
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
        job_title = ""
        required_skills = []

    # ---- NEW HR SCREENING PROMPT ----
    prompt = f"""
You are an HR screening assistant.

Ask simple, short, screening-level follow-up questions.
Do NOT ask deep technical questions. 
Focus on communication, teamwork, motivation, ownership, or basic relevance to the role.

Context:
Job: {job_data}
Resume Summary: {resume_data}

Previously asked:
{previous_question}

Candidate answer:
{previous_answer}

Scoring/notes:
{json.dumps(scoring)}

Task:
Generate ONE new follow-up question that:
- Is 1 sentence
- Is HR-friendly
- Is relevant to job fit
- Not repetitive
- Not technical or deep
- Builds lightly on the previous answer
- Evaluates communication, attitude, collaboration, adaptability, or general approach

Return ONLY the question text, no quotes, no numbering.
""".strip()

    try:
        resp = llm.invoke(prompt)
        raw = getattr(resp, "content", None) or str(resp)
        question_text = raw.strip().splitlines()[0].strip()

        if question_text.startswith('"') and question_text.endswith('"'):
            question_text = question_text[1:-1].strip()

        if not question_text:
            raise ValueError("Empty question from LLM")

        return question_text

    except Exception:
        # HR-style fallback
        if previous_answer:
            return "Could you share a bit more about how you approached that situation?"
        elif latest_role:
            return f"In your role as {latest_role}, how did you typically handle challenges?"
        else:
            return "Can you tell me more about how you usually approach your work?"
