from flask import Blueprint, request, jsonify
from flask_security import auth_required, current_user
from application.models import db, HRChatSession, HRChatMessage, JobPost
from application.chatagent.agent import agent_instance
from flask import current_app as app
import uuid
from flasgger import swag_from

from langchain_core.messages import HumanMessage, AIMessage

def serialize_message(m):
    """
    Convert DB message → LangChain message
    AI messages also carry metadata (UI components)
    """

    if m.sender == "HR":
        return HumanMessage(content=m.message_text)

    return AIMessage(
        content=m.message_text,
        additional_kwargs={"metadata": m.meta_data or {}}
    )


@app.route("/session/<job_post_id>", methods=["GET"])
@auth_required("token")
@swag_from("../swagger_specs/hr-chat-agent-session-creation.yaml")
def get_or_create_session(job_post_id):

    try:
        job_uuid = uuid.UUID(job_post_id)
    except:
        return jsonify({"error": "Invalid job_post_id"}), 400

    # Ensure job exists
    job = JobPost.query.filter_by(id=job_uuid).first()
    if not job:
        return jsonify({"error": "Job post not found"}), 404

    # Fetch existing session for this HR & job
    session = HRChatSession.query.filter_by(
        job_post_id=job_uuid,
        hr_user_id=current_user.id,
        status="Active"
    ).first()

    # If no session → create one
    if not session:
        session = HRChatSession(
            job_post_id=job_uuid,
            hr_user_id=current_user.id
        )
        db.session.add(session)
        db.session.commit()

    return jsonify({
        "session_id": str(session.id),
        "job_post_id": job_post_id,
        "hr_user_id": str(current_user.id),
    }), 200



@app.route("/chat/<session_id>", methods=["POST"])
@auth_required("token")
@swag_from("../swagger_specs/hr-chat-message.yaml")
def chat_one(session_id):
    data = request.get_json()
    user_message = data.get("text")
    print("Received message:", user_message)
    if not user_message:
        return jsonify({"error": "Missing message"}), 400

    try:
        session_uuid = uuid.UUID(session_id)
    except:
        return jsonify({"error": "Invalid session_id"}), 400

    session = HRChatSession.query.filter_by(
        id=session_uuid,
        hr_user_id=current_user.id
    ).first()

    if not session:
        return jsonify({"error": "Session not found"}), 404

    hr_msg = HRChatMessage(
        session_id=session.id,
        sender="HR",
        message_text=user_message,
        meta_data=None
    )
    db.session.add(hr_msg)
    db.session.commit()
    history = HRChatMessage.query.filter_by(session_id=session.id).order_by(HRChatMessage.created_at).all()

    formatted_messages = []
    for m in history:
        formatted_messages.append(serialize_message(m))
    job_post = JobPost.query.filter_by(id=session.job_post_id).first()
    # 3. Run the agent
    ai_reply = agent_instance.run(
        session_id=str(session.id),
        messages=formatted_messages,
        message=user_message,
        hr_email=current_user.email,
        job_id=str(session.job_post_id),
        job_title=job_post.title if job_post else "Software Engineer",
        hr_name=current_user.name
    )

    # 4. Save AI response
    ai_msg = HRChatMessage(
        session_id=session.id,
        sender="AI",
        message_text=ai_reply["text"],
        meta_data=ai_reply.get("metadata")
    )
    db.session.add(ai_msg)
    db.session.commit()

    return jsonify(ai_reply), 200


@app.route("/chat/history/<session_id>", methods=["GET"])
@auth_required("token")
@swag_from("../swagger_specs/hr-chat-history.yaml")
def get_history_one(session_id):

    try:
        session_uuid = uuid.UUID(session_id)
    except:
        return jsonify({"error": "Invalid session_id"}), 400

    messages = HRChatMessage.query.filter_by(session_id=session_uuid).order_by(HRChatMessage.created_at).all()

    history = []
    for m in messages:
        history.append({
            "id": str(m.id),
            "sender": m.sender,
            "text": m.message_text,
            "metadata": m.meta_data,
            "created_at": m.created_at.isoformat()
        })

    return jsonify(history), 200