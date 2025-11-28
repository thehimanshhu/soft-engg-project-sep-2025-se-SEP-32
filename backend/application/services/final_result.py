from datetime import datetime
from application.models import CandidateTestResult, db

def save_final_screening_result(session):
    test_result_id = session["test_result_id"]
    result = CandidateTestResult.query.get(test_result_id)

    answers = session["conversation"]
    scores = [a["score"] for a in answers]
    final_score = round(sum(scores) / len(scores), 2)

    if final_score >= 75: decision = "SELECT"
    elif final_score >= 55: decision = "REVIEW"
    else: decision = "REJECT"

    result.status = "Completed"
    result.completed_at = datetime.utcnow()

    result.ai_screening_data = {
        "final_score": final_score,
        "decision": decision,
        "questions_attempted": len(answers),
        "conversation": answers,
        "completed_at": datetime.utcnow().isoformat()
    }

    db.session.commit()

    return {
        "final_score": final_score,
        "decision": decision
    }
