import os
from datetime import datetime, timedelta, timezone
from typing import Dict, Any, List
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_huggingface import ChatHuggingFace, HuggingFaceEndpoint


load_dotenv()


def _format_datetime_utc(dt_str: str) -> datetime:
    # Accept ISO strings and coerce to UTC; fallback assumes naive is UTC
    dt = datetime.fromisoformat(dt_str.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _build_ics(summary: str, description: str, start: datetime, end: datetime, location: str, organizer_email: str, attendee_emails: List[str], meeting_link: str) -> str:
    uid = f"invite-{start.strftime('%Y%m%dT%H%M%SZ')}@example.com"
    attendee_lines = "".join(
        [
            f"ATTENDEE;ROLE=REQ-PARTICIPANT;PARTSTAT=NEEDS-ACTION;RSVP=TRUE:MAILTO:{email}\r\n"
            for email in attendee_emails
            if email
        ]
    )
    ics = (
        "BEGIN:VCALENDAR\r\n"
        "VERSION:2.0\r\n"
        "PRODID:-//AI Invite Generator//EN\r\n"
        "CALSCALE:GREGORIAN\r\n"
        "METHOD:REQUEST\r\n"
        "BEGIN:VEVENT\r\n"
        f"UID:{uid}\r\n"
        f"DTSTAMP:{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}\r\n"
        f"DTSTART:{start.strftime('%Y%m%dT%H%M%SZ')}\r\n"
        f"DTEND:{end.strftime('%Y%m%dT%H%M%SZ')}\r\n"
        f"SUMMARY:{summary}\r\n"
        f"DESCRIPTION:{description}\\nJoin: {meeting_link}\r\n"
        f"LOCATION:{location}\r\n"
        f"ORGANIZER;CN=Recruiter:MAILTO:{organizer_email}\r\n"
        f"{attendee_lines}"
        "END:VEVENT\r\n"
        "END:VCALENDAR\r\n"
    )
    return ics


class InviteGeneratorService:
    """Generate professional interview invites, meeting links, and ICS."""

    def __init__(self):
        api_key = os.environ.get("HUGGINGFACE_API_KEY") or os.environ.get("HF_API_TOKEN")
        if not api_key:
            raise ValueError(
                "HUGGINGFACE_API_KEY (or HF_API_TOKEN) not found in environment variables. "
                "Please set your Hugging Face API key in the .env file."
            )

        self.meeting_provider = os.environ.get("MEETING_PROVIDER", "custom")
        self.meeting_base_url = os.environ.get("MEETING_BASE_URL", "https://meet.example.com/")

        hf_llm = HuggingFaceEndpoint(
            repo_id="mistralai/Mixtral-8x7B-Instruct-v0.1",
            task="text-generation",
            huggingfacehub_api_token=api_key,
            max_new_tokens=600,
            temperature=0.2,
        )
        self.llm = ChatHuggingFace(llm=hf_llm)

        self.prompt = ChatPromptTemplate.from_template(
            (
                "Write a concise, professional, and warm interview invitation email.\n"
                "Use the details below and ensure clarity, brevity, and inclusivity.\n\n"
                "Details:\n"
                "- Candidate Name: {candidate_name}\n- Role: {role}\n- Interview Type: {interview_type}\n"
                "- Interviewers: {interviewers}\n- Date/Time (UTC): {start_dt} to {end_dt}\n- Duration: {duration_min} minutes\n"
                "- Location/Mode: {location}\n- Meeting Link: {meeting_link}\n- Additional Notes: {notes}\n\n"
                "Output strictly as plain text (no markdown). Include:\n"
                "- Subject line\n- Greeting with candidate name\n- Purpose and logistics (time, link)\n- What to expect / prep\n- Contact for changes\n- Polite closing\n"
            )
        )

    def _generate_meeting_link(self, roster_id: str) -> str:
        return f"{self.meeting_base_url}{roster_id}"

    def generate_invite(self, params: Dict[str, Any]) -> Dict[str, Any]:
        # Required
        candidate_name = params.get("candidate_name")
        role = params.get("role")
        start_iso = params.get("start_datetime")
        end_iso = params.get("end_datetime")
        organizer_email = params.get("organizer_email")
        candidate_email = params.get("candidate_email")
        roster_id = params.get("roster_id", "general")

        if not all([candidate_name, role, start_iso, end_iso, organizer_email, candidate_email]):
            raise ValueError("Missing required fields: candidate_name, role, start_datetime, end_datetime, organizer_email, candidate_email")

        start_dt = _format_datetime_utc(start_iso)
        end_dt = _format_datetime_utc(end_iso)
        duration_min = int((end_dt - start_dt).total_seconds() // 60)

        location = params.get("location", "Online")
        interview_type = params.get("interview_type", "Interview")
        interviewers = ", ".join(params.get("interviewers", [])) if isinstance(params.get("interviewers"), list) else params.get("interviewers", "")
        notes = params.get("notes", "")

        # Recipients: normalize possible lists/strings
        def _normalize_emails(value: Any) -> List[str]:
            if not value:
                return []
            if isinstance(value, list):
                return [str(v).strip() for v in value if str(v).strip()]
            # comma or semicolon separated
            return [v.strip() for v in str(value).replace(";", ",").split(",") if v.strip()]

        interviewer_emails = _normalize_emails(params.get("interviewer_emails"))
        hr_emails = _normalize_emails(params.get("hr_emails"))
        additional_recipients = _normalize_emails(params.get("additional_recipients"))

        meeting_link = params.get("meeting_link") or self._generate_meeting_link(roster_id)

        chain = self.prompt | self.llm
        email_text = chain.invoke({
            "candidate_name": candidate_name,
            "role": role,
            "interview_type": interview_type,
            "interviewers": interviewers,
            "start_dt": start_dt.strftime("%Y-%m-%d %H:%M UTC"),
            "end_dt": end_dt.strftime("%Y-%m-%d %H:%M UTC"),
            "duration_min": duration_min,
            "location": location,
            "meeting_link": meeting_link,
            "notes": notes,
        }).content.strip()

        # Build attendees list for ICS and response
        attendees_all = [
            candidate_email,
            *interviewer_emails,
            *hr_emails,
            *additional_recipients,
        ]

        ics_content = _build_ics(
            summary=f"Interview: {role}",
            description=email_text,
            start=start_dt,
            end=end_dt,
            location=location,
            organizer_email=organizer_email,
            attendee_emails=attendees_all,
            meeting_link=meeting_link,
        )

        return {
            "email_text": email_text,
            "meeting_link": meeting_link,
            "ics": ics_content,
            "start_datetime": start_dt.isoformat(),
            "end_datetime": end_dt.isoformat(),
            "duration_min": duration_min,
            "recipients": {
                "to": [candidate_email],
                "cc": [*interviewer_emails, *hr_emails, *additional_recipients],
                "all": attendees_all,
            },
        }

    def send_invite(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Generate the invitation and immediately deliver it via SMTP."""
        result = self.generate_invite(params)

        email_body = result["email_text"]
        # The LLM output already contains a subject line; extract it.
        # Assume the first line ends with a newline and is the subject.
        subject_line, _, body_without_subject = email_body.partition("\n")
        subject = subject_line.strip()
        body = body_without_subject.strip() if body_without_subject else email_body

      
        to = result["recipients"]["to"]
        cc = result["recipients"]["cc"]

        
        sender = EmailSender()
        sender.send_invite(
            subject=subject,
            body_text=body,
            ics_content=result["ics"],
            from_name="Recruiter",                     # you can make this configurable
            from_email=params["organizer_email"],
            to=to,
            cc=cc,
            reply_to=params.get("organizer_email"),
        )

        
        result["sent"] = True
        result["subject"] = subject
        return result


