from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from .db import SessionLocal, ComplaintRow
from .config import SLA_MAP_HOURS
from .notify import send_slack

def _scan_and_escalate():
    db: Session = SessionLocal()
    try:
        now = datetime.utcnow()
        rows = db.query(ComplaintRow).all()
        for r in rows:
            decision = r.decision or {}
            priority = decision.get("priority", "medium")
            sla_hours = decision.get("sla_hours", SLA_MAP_HOURS.get(priority, 24))
            deadline = r.created_at + timedelta(hours=sla_hours)
            if now > deadline and not decision.get("escalated"):
                msg = f"SLA breach: ticket #{r.id} priority={priority} subject={r.subject}"
                send_slack(msg)
                decision["escalated"] = True
                r.decision = decision
        db.commit()
    finally:
        db.close()

def start_scheduler():
    sched = BackgroundScheduler(daemon=True)
    sched.add_job(_scan_and_escalate, "interval", minutes=5)
    sched.start()
    return sched
