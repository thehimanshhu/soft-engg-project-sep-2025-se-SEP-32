import json, os
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)


def generate_strengths_and_feedback(conversation, job_data, resume_data):
    prompt = f"""
You are an AI Hiring Evaluator.

Analyze ALL candidate answers below and produce a consolidated summary.

JOB DESCRIPTION:
{json.dumps(job_data)}

RESUME:
{json.dumps(resume_data)}

CANDIDATE ANSWERS WITH SCORES:
{json.dumps(conversation)}

Generate a FINAL combined evaluation.

STRICT JSON OUTPUT ONLY:
{{
  "strengths": ["point1", "point2", "point3"],
  "ai_feedback": "short final feedback paragraph",
  "recommendation": "SELECT | REVIEW | REJECT"
}}
"""
    raw = llm.invoke(prompt).content.strip()

    try:
        return json.loads(raw)
    except:
        pass

    try:
        start = raw.index("{")
        end = raw.rindex("}") + 1
        clean = raw[start:end]
        return json.loads(clean)
    except:
        return {
            "strengths": [],
            "ai_feedback": "Invalid AI output",
            "recommendation": "REVIEW"
        }
