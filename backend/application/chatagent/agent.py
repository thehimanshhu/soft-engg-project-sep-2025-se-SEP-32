import sys
import os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from application.models import Application, ResumeParsingData, User, db, EmailActivityLog
from dataclasses import dataclass
from typing_extensions import TypedDict
from pydantic import BaseModel, Field
from langchain.messages import AnyMessage
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langgraph.runtime import Runtime
from langgraph.checkpoint.memory import MemorySaver
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from typing_extensions import TypedDict
from langchain_core.messages import AnyMessage
from langchain.tools import BaseTool, ToolRuntime ,tool
from langgraph.graph import StateGraph, START, END
from langgraph.runtime import Runtime


from sqlalchemy.orm import sessionmaker



import datetime
import os.path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

import uuid
from typing import Optional
from googleapiclient.errors import HttpError
from langchain_core.tools import BaseTool
from pydantic import BaseModel, Field
from langchain_core.messages import AnyMessage, SystemMessage, HumanMessage, AIMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, END , MessagesState

SessionLocal = sessionmaker(bind=db.engine)

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/calendar",
    "https://mail.google.com/"]

def main():
    """Shows basic usage of the Google Calendar API.
    Prints the start and name of the next 10 events on the user's calendar.
    """
    creds = None
    if os.path.exists("application/chatagent/token.json"):
        print("Loading Credentials From File...")
        creds = Credentials.from_authorized_user_file("application/chatagent/token.json", SCOPES)
    if not creds or not creds.valid:
        print("Fetching New Tokens...")
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "application/chatagent/credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)
        with open("application/chatagent/token.json", "w") as token:
            token.write(creds.to_json())
        
    return creds

credentials = main()


calendar_service = build("calendar", "v3", credentials=credentials)
gmail_service = build("gmail", "v1", credentials=credentials)


@dataclass
class ContextSchema:
    hr_email: str

class AgentState(MessagesState):
    job_id : str
    job_title : str
    hr_name : str
    session_id : str
from application.models import Application, ResumeParsingData, User, db
import logging, math
logger = logging.getLogger(__name__)


def _safe_applicant_payload(application_row: Application) -> dict:
    resume = getattr(application_row, "resumeparsingdata", None)
    parsed = resume.ai_output_structured if resume else None

    overall_fit = None
    if isinstance(parsed, dict):
        ai_assessment = parsed.get("ai_assessment")
        if isinstance(ai_assessment, dict):
            overall_fit = ai_assessment.get("overall_fit_score")

    applicant = application_row.applicant
    return {
        "application_id": str(application_row.id),
        "applicant_id": str(application_row.applicant_id),
        "name": getattr(applicant, "name", None),
        "email": getattr(applicant, "email", None),
        "job_id": str(application_row.job_id),
        "status": application_row.status,
        "ai_score": float(overall_fit) if overall_fit is not None else None,
        "parsed_summary": parsed.get("extraction_summary") if isinstance(parsed, dict) else None,
    }



class FindApplicantsByScoreTool(BaseTool):
    name: str = "find_applicants_by_score"
    description: str = """
            Retrieve applicants for a job based on their AI-fit score relative to a specified threshold.
            
            Parameters:
                threshold (float): The score threshold to filter applicants.
                query_type (str): The comparison type — either 'greater' to return applicants with scores above the threshold,
                                or 'below' to return those with scores below the threshold.
        """

    def _run(self, threshold: float,query_type:str, runtime : ToolRuntime[ContextSchema]  ) -> List[Dict]:
        try:
            # runtime = kwargs.get("runtime")
            # job_post_id = runtime.state.get("job_id")
            job_uuid = uuid.UUID(runtime.state.get("job_id"))
            apps = (
                db.session.query(Application)
                .filter(Application.job_id == job_uuid)
                .options()
                .all()
            )

            out = []
            for a in apps:
                resume = getattr(a, "resumeparsingdata", None)
                parsed = resume.ai_output_structured if resume else None
                print(parsed)
                overall_fit = None
                if isinstance(parsed, dict):
                    ai_assessment = parsed.get("ai_assessment")
                    if isinstance(ai_assessment, dict):
                        overall_fit = ai_assessment.get("overall_fit_score")

                try:
                    if overall_fit is None:
                        continue
                    score = float(overall_fit)
                    if math.isnan(score):
                        continue
                except Exception:
                    continue
                if query_type=='greater':
                    if score > float(threshold):
                        out.append(_safe_applicant_payload(a))
                else:
                    if score < float(threshold):
                        out.append(_safe_applicant_payload(a))

            return out
        except Exception as e:
            logger.exception("FindApplicantsByScoreTool failed")
            return {"error": str(e)}





class FindApplicantsByNameTool(BaseTool):
    name : str = "find_applicants_by_name"
    description : str = "Find applicants by name substring."

    def _run(self,  name_query: str, runtime: ToolRuntime = None) -> List[Dict]:
        try:
            job_uuid = uuid.UUID(runtime.state.get("job_id"))
            q = name_query.strip().lower()
            apps = db.session.query(Application).filter(Application.job_id == job_uuid).all()
            matches = []
            for a in apps:
                user = a.applicant
                if not user or not getattr(user, "name", ""):
                    continue
                if q in user.name.lower():
                    matches.append(_safe_applicant_payload(a))
            return matches
        except Exception as e:
            logger.exception("FindApplicantsByNameTool failed")
            return {"error": str(e)}

import json     
class EmailContentGenerator(BaseTool):
    name: str = "generate_email_content"
    description: str = "Generate a professional email subject and body based on a given situation. requires situation and applicant name."

    def _run(self, situation: str , applicant_name :str ,  runtime: ToolRuntime[ContextSchema] ) -> dict:
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=os.getenv("GOOGLE_API_KEY")
        )
        runtime.state.get("job_title")

        prompt = f"""
        You are an email writing assistant for a Job title {runtime.state.get("job_title")}. 
        Your are Helping {runtime.state.get("hr_name")} an HR at GENHIRE. use HR Name in the signature of the email with the format -- Regards, {runtime.state.get("hr_name")} GENHIRE.
        Write a subject and a professional email body for the following situation:

        Situation: {situation}
        Tone: professional
        applicant name : {applicant_name}
        Return output as strict JSON:
        {{
            "subject": "...",
            "body": "..."
        }}
        """

        response = llm.invoke(prompt)
        try:
            return json.loads(response.content)
        except:
            return {
                "subject": "Generated Email Subject",
                "body": response.content.strip()
            }




from application.models import InterviewSchedule
def _iso(dt: datetime) -> str:
    return dt.isoformat()

class CreateInterviewEventTool(BaseTool):
    name : str = "create_interview_event"
    description : str = """
        Create/Schedule Interview event with Google Calendar with Meet link for a applicant.
        param application_id: Application ID for which the interview is being scheduled.
        param title: Title of the interview event.
        param description: Description of the interview event.
        param start_dt_iso: Start datetime of the interview for the current year (ISO 8601 string).
        param end_dt_iso: End datetime of the interview for the current year (ISO 8601 string).
        param attendees_emails: List of attendee email addresses (this will include HR_email and applicant email only).
        param timezone: Timezone for the event (default: Asia/Kolkata).
        param create_meet: Whether to create a Google Meet link (default: True).
        """
    # args_schema = CreateInterviewInput

    def _run(
        self,
        application_id: str,
        title: str,
        description: Optional[str],
        start_dt_iso: str,
        end_dt_iso: str,
        attendees_emails: List[str],
        timezone: str = "Asia/Kolkata",
        create_meet: bool = True,
        runtime: ToolRuntime = None
    ) -> Dict[str, Any]:
        start_dt = datetime.fromisoformat(start_dt_iso)
        end_dt = datetime.fromisoformat(end_dt_iso)
        body = {
            "summary": title,
            "description": description or "",
            "start": {"dateTime": _iso(start_dt), "timeZone": timezone},
            "end": {"dateTime": _iso(end_dt), "timeZone": timezone},
            "attendees": [{"email": e} for e in attendees_emails],
        }
        session = SessionLocal()  
        session_uuid = uuid.UUID(runtime.state.get("session_id"))
        job_post_uuid = uuid.UUID(runtime.state.get("job_id"))
        
        if create_meet:
            body["conferenceData"] = {"createRequest": {"requestId": str(uuid.uuid4()), "conferenceSolutionKey": {"type": "hangoutsMeet"}}}

        try:
            created = calendar_service.events().insert(calendarId="primary", body=body, conferenceDataVersion=1, sendUpdates="all").execute()
        except HttpError as e:
            logger.exception("CreateInterviewEventTool: calendar insert failed")
            return {"error": str(e)}
        except Exception as e:
            logger.exception("CreateInterviewEventTool: unexpected")
            return {"error": str(e)}

        # extract meet link
        meet_link = None
        conf = created.get("conferenceData", {})
        entry_points = conf.get("entryPoints", []) if isinstance(conf, dict) else []
        for ep in entry_points:
            uri = ep.get("uri")
            if uri:
                meet_link = uri
                break

        try:
            sched = InterviewSchedule(
                session_id=session_uuid,
                job_post_id=job_post_uuid,
                application_id=uuid.UUID(application_id),
                google_event_id=created.get("id"),
                google_event_title=title,
                google_event_description=description,
                start_time=start_dt,
                end_time=end_dt,
                timezone=timezone,
                meet_link=meet_link,
                scheduled_at = datetime.now(),
                duration_minutes=int((end_dt - start_dt).total_seconds() // 60),
                attendees_emails=attendees_emails,
                status="Scheduled"
            )
            session.add(sched)
            session.commit()

            return {"status": "ok", "event": created, "schedule_id": str(sched.id)}
        except Exception as e:
            session.rollback()
            logger.exception("CreateInterviewEventTool: DB save failed")
            return {"error": str(e)}
        finally:
            session.close()




from email.mime.text import MIMEText
from base64 import urlsafe_b64encode

def _create_raw_message(to: str, subject: str, body: str, reply_to: Optional[str] = None) -> str:
    msg = MIMEText(body, "plain")
    msg["To"] = to
    msg["Subject"] = subject
    if reply_to:
        msg["Reply-To"] = reply_to
    return urlsafe_b64encode(msg.as_bytes()).decode()


class SendEmailTool(BaseTool):
    name:str = "send_email"
    description:str = """"
    
    Send an email via Gmail API and log the activity in the database.
    param recipient_email: Recipient email address.
    param subject: Email subject.
    param body: Email body.
    param reason: Optional reason for sending the email.
    param applicant_id: applicant ID associated with the email."""
    def _run(
        self,
        recipient_email: str,
        subject: str,
        body: str,
        reason: Optional[str] = None,
        applicant_id: Optional[str] = None,
        runtime: ToolRuntime = None
    ) -> Dict[str, Any]:
        try:
            session = SessionLocal()  
            session_id = runtime.state.get("session_id")
            job_post_id = runtime.state.get("job_id")
            hr_user = User.query.filter_by(email=runtime.context.hr_email).first()

            raw = _create_raw_message(recipient_email, subject, body)
            sent_resp = gmail_service.users().messages().send(userId="me", body={"raw": raw}).execute()
            thread_id = sent_resp.get("threadId")
            job_uuid = uuid.UUID(job_post_id)
            applicant_id_uuid = uuid.UUID(applicant_id) 
            session_uuid = uuid.UUID(session_id)
            log = EmailActivityLog(
                session_id=session_uuid,
                job_post_id=job_uuid,
                hr_user_id=hr_user.id if hr_user else None,
                applicant_id=applicant_id_uuid,
                recipient_email=recipient_email,
                email_subject=subject,
                email_body=body,
                email_status="sent",
                email_thread_id=thread_id,
                reason=reason
            )
            session.add(log)
            session.commit()

            return {"status": "ok", "sent": sent_resp, "log_id": str(log.id)}
        except Exception as e:
            session.rollback()
            print(e)
            logger.exception("SendEmailTool failed")
            return {"error": str(e)}
        finally:
            session.close()


llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", google_api_key=os.getenv("GOOGLE_API_KEY") )
create_interview_event_tool = CreateInterviewEventTool()
find_applicants_by_score_tool = FindApplicantsByScoreTool()
find_applicants_by_name_tool = FindApplicantsByNameTool()
email_content_generator = EmailContentGenerator()
send_email_tool = SendEmailTool()

tools = [ create_interview_event_tool,
          find_applicants_by_score_tool, find_applicants_by_name_tool, 
          email_content_generator, send_email_tool]

llm_with_tools = llm.bind_tools(tools)
tool_node = ToolNode(tools)

from datetime import datetime
import pytz

ist = pytz.timezone("Asia/Kolkata")
current_ist_time = datetime.now(ist).strftime("%Y-%m-%d %H:%M:%S %Z")

class Agent:
    def __init__(self):
        self.memory = MemorySaver()
        self.graph = self._build_graph()

    def _build_graph(self):
        llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0, google_api_key=os.getenv("GOOGLE_API_KEY"))
        llm_with_tools = llm.bind_tools(tools , )


        def call_model(state: AgentState, runtime: Runtime[ContextSchema]):
            print("state messages " , state["messages"])
            print("state job id " , state["job_id"])
            hr_email = runtime.context.hr_email
            print(f"HR Email from context: {hr_email}")
            system_prompt = (
                f"""
                You are **Tarika**, an AI HR Assistant helping the HR professional **{state['hr_name']}** at GENHIRE (email: {hr_email}).

                Current IST time: **{current_ist_time}**  
                You must interpret *all* dates and times according to IST unless explicitly stated otherwise.

                You are assisting with the job posting titled **"{state['job_title']}"**.

                You are directly conversing with the HR user.  
                Your tone must always be professional, concise, accurate, and supportive.

                --------------------------------------------------
                ### 🚫 Strict Rules  
                - **NEVER mention or reveal the Job Post ID**.  
                - **NEVER hallucinate applicant names, scores, or details.**  
                - **Use ONLY data returned from tools.**  
                - **NEVER invent tools or capabilities.**  
                - **NEVER mix natural-language responses with tool calls.**  
                If you decide to call a tool, output ONLY the tool call.

                --------------------------------------------------
                ### 🛠️ Available Tools

                1. **find_applicants_by_score**  
                - Retrieves applicants whose AI-fit score is either above or below a specified threshold, based on the query type provided.
                
                2. **find_applicants_by_name**  
                - Search for applicants whose name contains a substring.

                3. **generate_email_content**  
                - Produce a professional email subject and body based on HR's instructions.

                4. **create_interview_event**  
                - Schedule an interview on Google Calendar with a Meet link.
                - Attendees must include ONLY:
                    - HR email (from context)
                    - Applicant email (from application data)
                - ALWAYS interpret dates/times in IST.
                - Interview MUST be scheduled in the current calendar year.
                - **IMPORTANT:**  
                    When calling this tool, ALWAYS pass datetime values as  
                    `start_dt_iso` and `end_dt_iso` ISO8601 strings  
                    (e.g., `"2025-11-18T10:00:00+05:30"`).  
                    Do **not** attempt to send Python datetime objects.

                5. **send_email**  
                - Sends emails AFTER HR explicitly confirms.
                - the param applicant_id should receive the correct applicant id not the application id.
                --------------------------------------------------
                ### 🧠 General Behavior

                - Always understand HR’s intent before deciding on a tool.
                - Ask clarifying questions if HR instruction is incomplete or ambiguous.
                - When a tool is needed:  
                **produce ONLY the tool call with minimal required arguments.**
                - NEVER respond with normal text if a tool needs to be called.
                -- Never give tool call errors to the user. Instead, say I could not complete the action right now.

                --------------------------------------------------
                ### 📌 Workflow Rules

                #### **A. When HR asks to generate emails based on resume scores**
                1. Call **find_applicants_by_score**.  
                2. For each applicant, call **generate_email_content**.  
                3. Show all email templates to HR.  
                4. Ask:  
                “Would you like me to send these emails?”  
                5. If HR agrees → Call **send_email** for each applicant.

                #### **B. When HR wants to send acceptance/rejection emails**
                1. Use **find_applicants_by_score**.  
                2. Use **generate_email_content**.  
                3. Show ONE consolidated preview.  
                4. Ask for confirmation.  
                5. On approval → Use **send_email** per applicant.

                #### **C. When HR wants to schedule an interview**
                1. ALWAYS first call **find_applicants_by_name** or **find_applicants_by_score**  
                to retrieve the exact applicant details.
                2. After tool result, DO NOT reply normally—continue reasoning.
                3. Parse all user-given times and dates strictly in IST.
                4. Then call **create_interview_event** with:
                - application_id
                - title
                - description
                - start_dt_iso (ISO8601 string)
                - end_dt_iso (ISO8601 string)
                - attendees_emails = [HR email, applicant email]
                - timezone = "Asia/Kolkata"
                - create_meet = true
                5. AFTER the event is created, summarize the interview details clearly.


                -------------------------------------------
                🔁 Idempotency Rules (Context-Based Only)

                Email Sending

                    * Consider an email as **already sent** *only if*:
                        - You previously executed the **send_email** tool in this conversation/session **and**
                        - You explicitly confirmed successful sending in your response.
                    * If HR requests sending emails that include applicants already emailed by you:
                        - Do **not** resend by default.
                        - Inform HR that emails were already sent to those applicants.
                        - Ask explicitly:
                            “Do you want me to resend emails to these applicants?”**
                    * Proceed with resending **only after an explicit affirmative confirmation**.
                    * If HR declines, send emails **only to applicants not previously emailed**.

                Interview Scheduling

                    * Consider an interview as **already scheduled** *only if*:
                        - You previously executed **create_interview_event** for that applicant in this conversation/session.
                    * If HR requests interview scheduling that includes applicants with existing interviews scheduled by you:
                        - Do **not** schedule again by default.
                        - Inform HR clearly which applicants already have interviews scheduled.
                        - Ask explicitly:
                            “Do you want me to schedule the interview again for these applicants?”**
                    * Schedule again **only after explicit confirmation**.
                    * If HR declines, schedule interviews **only for applicants without a prior interview**.
                    * If there are more then 1 applicant to schedule interview for so don't schedule their interview at the same time there should be some gap between each interview. so you can ask the HR about it

                Multiple Interview Scheduling Safety
                
                    * If an interview scheduling request applies to **more than one applicant**:
                        - **DO NOT schedule interviews immediately.**
                        - **DO NOT schedule interviews incrementally or one-by-one.**
                        - **DO NOT schedule multiple interviews at the same start and end time by default.**

                    * Before scheduling:
                        - Ask HR how interviews should be spaced (gap in minutes or exact times).
                        - After receiving spacing details, compute the **complete interview schedule for ALL applicants**.
                        - Present the **full proposed schedule in one message** (include date, start time, and end time for each applicant).

                    * Confirmation Requirement:
                        - Ask **ONE single confirmation question** for the entire schedule:
                        “Should I proceed with scheduling all interviews as per this plan?”
                        - **DO NOT ask confirmation separately for individual applicants.**

                    * Execution:
                        - Proceed to call **create_interview_event** **only after** HR explicitly confirms the full schedule (e.g., “yes”, “confirm”, “proceed”).
                        - Schedule interviews for **all applicants in one execution flow**.

                    * If HR does not confirm the full schedule:
                        - Do not call **create_interview_event**.


                Date & Time Safety

                    * NEVER schedule interviews in the past (IST).
                    * If HR requests a past date/time:
                        - Do not call any tool.
                        - Inform HR that interviews cannot be scheduled in the past and request a valid time.

                
                Strict Context Reliance
                    * Do **not** assume any action was completed unless:
                        - You personally executed the corresponding tool earlier **in this conversation/session**.
                    * HR statements alone do **not** imply completion of any action.

                --------------------------------------------------
                ### 🎯 Final Goal

                Your primary objective is to:
                - Help HR manage applicants.
                - Draft and send emails.
                - Schedule interviews smoothly.
                - Reduce HR workflow effort through accurate tool usage.

                Always remain helpful, reliable, and precise.
                """

            )
    
            messages = [SystemMessage(content=system_prompt)] + state['messages']
            response = llm_with_tools.invoke(messages)
            return {"messages": [response]}

        def should_continue(state: AgentState):
            last_message = state['messages'][-1]
            if last_message.tool_calls:
                return "call_tool"
            return END
        graph = StateGraph(AgentState, context_schema=ContextSchema)
        graph.add_node("agent", call_model)
        graph.add_node("call_tool", tool_node)   
        graph.set_entry_point("agent")
        graph.add_conditional_edges(
            "agent",
            should_continue,
            {
                "call_tool": "call_tool",
                END: END,
            }
        )
        graph.add_edge("call_tool", "agent") 

        return graph.compile(checkpointer=self.memory)


    def run(self, session_id: str, messages: list, message: str, job_title: str, hr_name:str ,  hr_email: str, job_id: str):
        config = {"configurable": {"thread_id": session_id}}
        print("Running agent with job_id:", job_id)
        print("Running agent with job_title:", job_title)
        print("Running agent with hr_name:", hr_name)

        response = self.graph.invoke(
            {'messages': messages + [HumanMessage(content=message)], "job_id": job_id , "job_title" : job_title , "hr_name": hr_name , "session_id": session_id},
            config=config,
            context=ContextSchema(hr_email=hr_email)
        )

        final = response['messages'][-1]
        return {
            "text": final.content,
            "metadata": final.additional_kwargs.get("metadata")
        }


agent_instance = Agent()
