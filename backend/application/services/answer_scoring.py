import json, os
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

def score_answer(answer, job_data, resume_data):
    prompt = f"""
    You are an AI HR Screening Evaluator.

    Evaluate the candidate answer based on JD + Resume.

    JOB DESCRIPTION:
    {json.dumps(job_data)}

    RESUME DATA:
    {json.dumps(resume_data)}

    ANSWER:
    {answer}

    SCORING WEIGHTAGE:
    - Skill relevance → 40
    - Experience alignment → 30
    - Communication clarity → 20
    - Attitude/ownership → 10

    Return JSON ONLY as:
    {{
        "skill": <0-40>,
        "experience": <0-30>,
        "communication": <0-20>,
        "attitude": <0-10>,
        "feedback": "one line review"
    }}

    No extra text.
    """

    raw = llm.invoke(prompt).content.strip()

    if not raw.startswith("{"):
        try:
            raw = raw[raw.index("{") : raw.rindex("}") + 1]
        except:
            return {"skill":0,"experience":0,"communication":0,"attitude":0,"feedback":"Invalid AI output"}

    return json.loads(raw)
