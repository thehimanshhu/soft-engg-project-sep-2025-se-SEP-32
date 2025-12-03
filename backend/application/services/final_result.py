from datetime import datetime
from application.models import CandidateTestResult, Application, db
from .generate_strengths_and_feedback import generate_strengths_and_feedback

def save_final_screening_result(session):
    test_result_id = session["test_result_id"]
    result = CandidateTestResult.query.get(test_result_id)

    answers = session["conversation"]
    scores = [a["score"] for a in answers]
    final_score = round(sum(scores) / len(scores), 2)

    application = Application.query.get(result.application_id)
    if application:
        application.ai_score = final_score

    if final_score >= 75:
        decision = "SELECT"
    elif final_score >= 55:
        decision = "REVIEW"
    else:
        decision = "REJECT"

    ai_summary = generate_strengths_and_feedback(
        conversation=answers,
        job_data=session["job_data"],
        resume_data=session["resume_data"]
    )

    strengths = ai_summary.get("strengths", [])
    ai_feedback = ai_summary.get("ai_feedback", "")
    ai_recommendation = ai_summary.get("recommendation", decision)

    result.status = "Completed"
    result.completed_at = datetime.utcnow()

    result.ai_screening_data = {
        "final_score": final_score,
        "decision": decision,
        "ai_recommendation": ai_recommendation,
        "strengths": strengths,
        "ai_feedback": ai_feedback,
        "questions_attempted": len(answers),
        "conversation": answers,
        "completed_at": datetime.utcnow().isoformat()
    }

    db.session.commit()

    return {
        "final_score": final_score,
        "decision": decision,
        "strengths": strengths,
        "ai_feedback": ai_feedback,
        "ai_recommendation": ai_recommendation
    }
