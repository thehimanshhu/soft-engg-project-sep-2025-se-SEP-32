from datetime import datetime
from application.models import CandidateTestResult, Application, db
from .generate_strengths_and_feedback import generate_strengths_and_feedback

def save_final_screening_result(session):
    """
    Save final HR-screening results, with evaluation focused on the conversation
    (answers + scores), not the resume or JD.
    """

    test_result_id = session["test_result_id"]
    result = CandidateTestResult.query.get(test_result_id)

    # Conversation answers + scoring
    answers = session["conversation"]
    scores = [a["score"] for a in answers]

    # Final averaged numeric score
    final_score = round(sum(scores) / len(scores), 2)

    # Update application AI score
    application = Application.query.get(result.application_id)
    # if application:
    #     application.ai_score = final_score

    # BASELINE DECISION (before LLM recommendation)
    if final_score >= 75:
        decision = "SELECT"
    elif final_score >= 55:
        decision = "REVIEW"
    else:
        decision = "REJECT"

    # --- LLM FINAL SUMMARY (Conversation-Focused) ---
    ai_summary = generate_strengths_and_feedback(
        conversation=answers,                # ONLY conversation matters
        job_data=session["job_data"],        # context, not scoring
        resume_data=session["resume_data"]   # context, not scoring
    )

    strengths = ai_summary.get("strengths", [])
    ai_feedback = ai_summary.get("ai_feedback", "")

    # LLM recommendation is optional;
    # if missing or invalid, fallback to baseline numeric decision
    ai_recommendation = ai_summary.get("recommendation", decision)
    if ai_recommendation not in ["SELECT", "REVIEW", "REJECT"]:
        ai_recommendation = decision

    # --- Update database ---
    result.status = "Completed"
    result.completed_at = datetime.utcnow()

    result.ai_screening_data = {
        "final_score": final_score,
        "decision": decision,                  # numeric criteria result
        "ai_recommendation": ai_recommendation, # LLM conversation assessment
        "strengths": strengths,
        "ai_feedback": ai_feedback,
        "questions_attempted": len(answers),
        "conversation": answers,
        "completed_at": datetime.utcnow().isoformat()
    }

    db.session.commit()

    # --- Response to frontend ---
    return {
        "final_score": final_score,
        "decision": decision,
        "strengths": strengths,
        "ai_feedback": ai_feedback,
        "ai_recommendation": ai_recommendation,
    }
