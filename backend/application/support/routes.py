import uuid
import json
from flask import current_app, request, jsonify
from application.models import SupportChatSession, SupportChatMessage, SupportTicket, db
from flask_security import auth_required, current_user
from langchain_google_genai import ChatGoogleGenerativeAI
import os
from flask import current_app   as app
from dotenv import load_dotenv
from flasgger import swag_from
load_dotenv()
@app.route("/support/ticket/create", methods=["POST"])
@auth_required("token")
@swag_from("../swagger_specs/support-post.yaml")
def create_support_ticket():
    try:
        data = request.json or {}

        subject = data.get("subject")
        description = data.get("description")

        if not subject or not description:
            return jsonify({"error": "subject and description are required"}), 400

        session = SupportChatSession(user_id=current_user.id)
        db.session.add(session)
        db.session.flush()

        api_key = os.getenv("GOOGLE_API_KEY")
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            temperature=0,
            google_api_key=api_key
        )

        system_prompt = """
            You are an automated support ticket classifier.
            You must return JSON only.

            Classify the ticket into:

            1. category → one of:
            - "Functional"
            - "Technical"
            - "Non-Functional"

            2. priority → an integer:
            - 1 = High urgency
            - 2 = Medium urgency
            - 3 = Low urgency

            Rules:
            - Functional: issues with features, usability, expected behavior
            - Technical: bugs, errors, crashes, performance issues
            - Non-Functional: UI issues, content issues, enhancement requests

            Output must be strict JSON:
            {
            "category": "...",
            "priority": <number>
            }
            """

        final_prompt = f"""
                        Subject: {subject}
                        Description: {description}
                        """

        response = llm.invoke([{"role": "system", "content": system_prompt},
                               {"role": "user", "content": final_prompt}] , response_mime_type="application/json" )

        try:
            llm_json = json.loads(response.content)
            print("LLM JSON Response:", llm_json)
        except:
            return jsonify({"error": "LLM returned invalid JSON", "raw": response.content}), 500

        ai_category = llm_json.get("category")
        ai_priority = llm_json.get("priority")

        ticket = SupportTicket(
            session_id=session.id,
            user_id=current_user.id,
            subject=subject,
            description=description,
            ai_category=ai_category,
            ai_priority=str(ai_priority),
            reply_history=[]
        )

        db.session.add(ticket)
        db.session.commit()

        
        return jsonify({
            "ticket_id": str(ticket.id),
            "subject": subject,
            "description": description,
            "ai_category": ai_category,
            "ai_priority": ai_priority,
            "session_id": str(session.id)
        })

    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
    
@app.route("/support/tickets", methods=["GET"])
@auth_required("token")
@swag_from("../swagger_specs/support-get.yaml")
def fetch_support_tickets():
    try:
    
        if "support" not in [r.name.lower() for r in current_user.roles]:
            return jsonify({"error": "Access denied. Support role required."}), 403

        status_filter = request.args.get("status")  
        
        query = SupportTicket.query

        if status_filter:
            query = query.filter(SupportTicket.status.ilike(status_filter))

        tickets = query.order_by(SupportTicket.created_at.desc()).all()

        results = []
        for t in tickets:
            session = t.session

            results.append({
                "ticket_id": str(t.id),
                "subject": t.subject,
                "description": t.description,
                "status": t.status,
                "ai_category": t.ai_category,
                "ai_priority": t.ai_priority,
                "created_at": t.created_at.isoformat(),

                "session": {
                    "session_id": str(session.id) if session else None,
                    "user_id": str(session.user_id) if session else None,
                    "created_at": session.created_at.isoformat() if session else None
                }
            })

        return jsonify({
            "count": len(results),
            "tickets": results
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500    