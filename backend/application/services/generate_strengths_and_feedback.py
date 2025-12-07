import json, os
from langchain_google_genai import ChatGoogleGenerativeAI

llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

def generate_strengths_and_feedback(conversation, job_data, resume_data):
    """
    Produce a conversation-focused final evaluation.
    Strengths and feedback are based primarily on what the candidate SAID
    during the interview, not on resume or JD alone.
    """

    prompt = f"""
You are an HR Hiring Evaluator.

Your evaluation must focus PRIMARILY on:
- What the candidate SAID in each answer
- Communication quality
- Professionalism, tone, clarity
- Thought process and coherence
- Relevance of responses to the questions asked
- Consistency across answers
- Confidence and attitude

SECONDARY (supporting only, not main): job_data and resume_data.

INPUT:
JOB DESCRIPTION:
{json.dumps(job_data)}

RESUME:
{json.dumps(resume_data)}

COMPLETE INTERVIEW TRANSCRIPT WITH SCORES:
{json.dumps(conversation)}

TASK:
Generate a FINAL evaluation that reflects the candidate’s performance **based on the conversation itself**, not on resume speculation.

STRICT JSON OUTPUT ONLY:
{{
  "strengths": ["conversation-based point1", "conversation-based point2"],
  "ai_feedback": "A short paragraph (2–3 sentences) summarizing how the candidate performed in the conversation.",
  "recommendation": "SELECT | REVIEW | REJECT"
}}

RULES:
- Strengths must come from the conversation (clarity, structure, examples, attitude, communication).
- Feedback must mention conversational behavior, not resume details.
- Recommendation should be based on how well the candidate communicated and responded.
- DO NOT add any explanation outside the JSON.
"""

    raw = llm.invoke(prompt).content.strip()

    # Try direct JSON parsing
    try:
        return json.loads(raw)
    except:
        pass

    # Try extracting JSON if Gemini added text
    try:
        start = raw.index("{")
        end = raw.rindex("}") + 1
        clean = raw[start:end]
        return json.loads(clean)
    except:
        return {
            "strengths": [],
            "ai_feedback": "Unable to parse evaluation output.",
            "recommendation": "REVIEW"
        }
