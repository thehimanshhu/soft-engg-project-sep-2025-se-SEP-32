import os, json
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

def generate_initial_question(job_data, resume_data):
    """
    Generate a short initial interview question that references the job
    description and the candidate's relative experience (latest role / years).
    Returns a single concise question string.
    """
    # extract useful resume facts with safe defaults
    extraction = resume_data.get("extraction_summary", {}) if isinstance(resume_data, dict) else {}
    total_exp = extraction.get("total_experience_years", None)
    latest_role = extraction.get("latest_role", "")
    latest_company = extraction.get("latest_company", "")
    ai_tags = extraction.get("ai_tags", [])

    # build short context snippets for the prompt
    job_title = ""
    if isinstance(job_data, dict):
        # try common generated_jd locations
        job_title = job_data.get("Position", {}).get("Job_Title", "") or job_data.get("Job_Title", "") or job_data.get("Role_Overview", "")
        required_skills = job_data.get("Skills_Required", []) or job_data.get("skills_required", []) or job_data.get("Skills", [])
    else:
        required_skills = []

    # create prompt
    prompt = f"""
You are an experienced interviewer. Create one concise spoken question (<= 20 words) for a candidate who applied to the role: "{job_title}".
Use the candidate facts below to make the question directly relevant to their experience and the job.

CANDIDATE FACTS:
- Latest role: {latest_role} at {latest_company}
- Total years experience: {total_exp}
- Resume tags/skills: {', '.join(ai_tags) if ai_tags else 'N/A'}

JOB SKILLS (top 6): {', '.join(required_skills[:6]) if isinstance(required_skills, list) else required_skills}

INSTRUCTIONS:
- Produce exactly ONE concise interview question (no explanation).
- Make it ask about the candidate's hands-on experience or a project related to required skills.
- Keep it suitable for TTS and under 20 words.
Return only the question.
""".strip()

    try:
        resp = llm.invoke(prompt)
        raw = getattr(resp, "content", None) or str(resp)
        question = raw.strip().splitlines()[0].strip()
        if question.startswith('"') and question.endswith('"'):
            question = question[1:-1].strip()
        return question
    except Exception:
        # safe fallback using available resume facts
        if latest_role and total_exp:
            return f"Tell me about a key project you led as {latest_role} in your {int(total_exp)} years of experience."
        elif latest_role:
            return f"Tell me about a key project you led as {latest_role}."
        else:
            return "Tell me about your most relevant project related to this role."
