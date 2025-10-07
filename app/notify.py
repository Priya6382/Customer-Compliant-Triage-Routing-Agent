import smtplib
from email.mime.text import MIMEText
import requests
from .config import settings

def send_ack_email(to_addr: str, subject: str, body: str) -> bool:
    if not (settings.SMTP_HOST and settings.SMTP_FROM and to_addr):
        return False
    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = settings.SMTP_FROM
    msg["To"] = to_addr
    try:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            server.starttls()
            if settings.SMTP_USER and settings.SMTP_PASS:
                server.login(settings.SMTP_USER, settings.SMTP_PASS)
            server.sendmail(settings.SMTP_FROM, [to_addr], msg.as_string())
        return True
    except Exception as e:
        print(f"[WARN] SMTP send failed: {e}")
        return False

def send_slack(text: str) -> bool:
    if not settings.SLACK_WEBHOOK_URL:
        return False
    try:
        requests.post(settings.SLACK_WEBHOOK_URL, json={"text": text}, timeout=5)
        return True
    except Exception as e:
        print(f"[WARN] Slack webhook failed: {e}")
        return False
