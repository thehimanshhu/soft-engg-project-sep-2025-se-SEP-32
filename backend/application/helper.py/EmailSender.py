import smtplib
from email.message import EmailMessage
from email.utils import formataddr, make_msgid
from typing import List, Dict, Any
import os


class EmailSender:
    """Simple SMTP email sender that can attach an .ics file."""
    def __init__(self):
        self.host = os.getenv("SMTP_HOST")
        self.port = int(os.getenv("SMTP_PORT", 587))
        self.user = os.getenv("SMTP_USER")
        self.password = os.getenv("SMTP_PASSWORD")
        self.use_tls = os.getenv("SMTP_USE_TLS", "true").lower() in ("true", "1", "yes")

        if not all([self.host, self.port, self.user, self.password]):
            raise ValueError("SMTP configuration missing in environment variables.")

    def _connect(self) -> smtplib.SMTP:
        server = smtplib.SMTP(self.host, self.port, timeout=20)
        if self.use_tls:
            server.starttls()
        server.login(self.user, self.password)
        return server

    def send_invite(
        self,
        subject: str,
        body_text: str,
        ics_content: str, 
        from_name: str,
        from_email: str,
        to: List[str],
        cc: List[str] | None = None,
        reply_to: str | None = None,
    ) -> None:
        """Compose a multipart email with a calendar attachment and send it."""
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = formataddr((from_name, from_email))
        msg["To"] = ", ".join(to)
        if cc:
            msg["Cc"] = ", ".join(cc)
        if reply_to:
            msg["Reply-To"] = reply_to

        # Plain‑text body (the LLM already includes a subject line, but we set it here)
        msg.set_content(body_text)

        # Attach the .ics file
        ics_bytes = ics_content.encode("utf-8")
        ics_cid = make_msgid()
        msg.add_attachment(
            ics_bytes,
            maintype="text",
            subtype="calendar",
            method="REQUEST",           # tells clients it’s a meeting request
            filename="invite.ics",
            cid=ics_cid,
        )

        # Send
        all_recipients = to + (cc or [])
        with self._connect() as server:
            server.send_message(msg, from_addr=from_email, to_addrs=all_recipients)

        print(f"✅ Invitation sent to {', '.join(to)} (cc: {', '.join(cc or [])})")