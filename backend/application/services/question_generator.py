import os, json
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

def generate_screening_questions(job_data, resume_data, count=7):
    """
    Generates screening-round interview questions using JD + Resume.
    First 2 questions are fixed personal intro/warm-up.
    Remaining (count-2) are AI generated.
    """

    fixed_questions = [
        "Can you start with a brief introduction about yourself?",
        "Can you walk me through your professional background and key strengths?"
    ]

    dyn_count = count - len(fixed_questions)
    if dyn_count < 1:
        return fixed_questions[:count]  # failsafe if count is too small

    # === Prompt for dynamic part ===
    prompt = f"""
    Generate {dyn_count} additional screening interview questions 
    based strictly on the Job Description & Resume below.

    JOB DESCRIPTION:
    {json.dumps(job_data)}

    RESUME DATA:
    {json.dumps(resume_data)}

    RULES:
    - Screening round — not deep system design
    - 40% skills, 30% experience, 20% communication, 10% soft skills
    - Short, clear, one-sentence questions
    - Relevant to THIS profile + THIS role
    - MUST return pure JSON list: ["Q1","Q2",...]
    - No numbering, no extra text
    """

    raw = llm.invoke(prompt).content.strip()

    # === recovery if model adds text around JSON ===
    if not raw.startswith("["):
        try:
            raw = raw[raw.index("[") : raw.rindex("]") + 1]
        except:
            print(" INVALID AI RESPONSE:\n", raw)
            return fixed_questions

    try:
        dynamic_questions = json.loads(raw)
    except:
        print(" JSON PARSE FAIL — PARTIAL RESPONSE USED:\n", raw)
        dynamic_questions = []

    return fixed_questions + dynamic_questions
