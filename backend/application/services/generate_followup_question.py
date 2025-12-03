import os, json
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

def generate_followup_question(job_data, resume_data, previous_question, previous_answer, scoring):
    """
    Generate a single follow-up question that:
    - digs deeper into the candidate's previous answer,
    - ties the follow-up to the JD or to gaps/strengths inferred from resume_data,
    - focuses on concrete actions, metrics, trade-offs or ownership.
    Returns one concise question string suitable for spoken TTS.
    """

    # Extract concise resume signals (safe)
    extraction = resume_data.get("extraction_summary", {}) if isinstance(resume_data, dict) else {}
    total_exp = extraction.get("total_experience_years", None)
    latest_role = extraction.get("latest_role", "")
    skills_list = []
    structured = resume_data.get("structured_data", {}) if isinstance(resume_data, dict) else {}
    skills_list = [s.get("name") for s in structured.get("skills", []) if isinstance(s, dict)] if structured.get("skills") else []

    # Pull job skill highlights
    if isinstance(job_data, dict):
        job_title = job_data.get("Position", {}).get("Job_Title", "") or job_data.get("Job_Title", "") or job_data.get("Role_Overview", "")
        required_skills = job_data.get("Skills_Required", []) or job_data.get("Skills_Required", []) or job_data.get("Skills_Required", []) or job_data.get("Skills", [])
    else:
        job_title = ""
        required_skills = []

    # Build the prompt emphasizing relevance to JD and experience
    prompt = f"""
You are a pragmatic technical interviewer. Using the job requirements and candidate resume facts, produce one concise follow-up spoken question that digs deeper than the candidate's previous answer.
Do NOT add any explanation — return ONLY one question.

JOB TITLE: {job_title}
JOB SKILLS (top 6): {', '.join(required_skills[:6]) if isinstance(required_skills, list) else required_skills}

CANDIDATE SKILLS: {', '.join(skills_list[:6]) if skills_list else 'N/A'}
CANDIDATE LATEST ROLE: {latest_role}
CANDIDATE YEARS: {total_exp}

PREVIOUS QUESTION: {previous_question}
CANDIDATE ANSWER: {previous_answer}
SCORE BREAKDOWN: {json.dumps(scoring)}

GUIDELINES:
- Make the question target a specific technical detail, decision, metric, ownership, or trade-off the candidate mentioned.
- If the candidate lacks experience in a required skill, produce a question that probes transferable knowledge or problem-solving approach.
- Keep it <= 25 words and TTS-friendly.
Return only the question.
""".strip()

    try:
        resp = llm.invoke(prompt)
        raw = getattr(resp, "content", None) or str(resp)
        question_text = raw.strip().splitlines()[0].strip()
        # strip surrounding quotes if any
        if question_text.startswith('"') and question_text.endswith('"'):
            question_text = question_text[1:-1].strip()
        # safety: ensure non-empty
        if not question_text:
            raise ValueError("Empty question from LLM")
        return question_text
    except Exception:
        # fallback: create a contextual question based on available info
        if skills_list:
            skill = skills_list[0]
            return f"Can you describe a concrete challenge you solved using {skill}, and the result?"
        elif latest_role:
            return f"What was the biggest technical trade-off you made in your role as {latest_role}?"
        else:
            return "Can you describe a specific technical challenge you solved and the outcome?"

