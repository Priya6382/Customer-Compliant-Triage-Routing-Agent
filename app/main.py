from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from .db import init_db, SessionLocal, ComplaintRow
from .schemas import ComplaintIn, TriageDecision, Complaint
from .nlp import clean_text, extract_metadata, classify_categories, analyze_sentiment
from .priority import compute_priority
from .routing import choose_route
from .config import CATEGORY_LIST
from .sla import start_scheduler
from .notify import send_ack_email
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from fastapi import Request



app = FastAPI(title="Customer Complaint Triage & Routing Agent")
init_db()
sched = start_scheduler()

templates = Jinja2Templates(directory="app/templates")

def _triage(complaint: ComplaintIn) -> TriageDecision:
    text = clean_text(complaint.text)
    extracted = extract_metadata(complaint.subject or "", text)
    cats, conf = classify_categories(text, CATEGORY_LIST)
    sentiment, sent_score = analyze_sentiment(text)
    priority, pri_score, sla_hours = compute_priority(sentiment, extracted)
    route_to = choose_route(cats or ["other"])
    return TriageDecision(
        categories=cats or ["other"],
        categories_confidence=conf or [0.0],
        sentiment=sentiment,
        sentiment_score=sent_score,
        priority=priority,
        priority_score=pri_score,
        route_to=route_to,
        sla_hours=sla_hours,
        extracted=extracted
    )

@app.post("/ingest/webhook")
def ingest(complaint: ComplaintIn):
    decision = _triage(complaint)
    db: Session = SessionLocal()
    try:
        row = ComplaintRow(
            customer_email=complaint.customer_email,
            customer_name=complaint.customer_name,
            channel=complaint.channel,
            subject=complaint.subject,
            text=complaint.text,
            meta=complaint.metadata,
            decision=decision.model_dump(),
        )
        db.add(row)
        db.commit()
        db.refresh(row)
    finally:
        db.close()

    # Optional acknowledgement
    if complaint.customer_email:
        send_ack_email(
            to_addr=complaint.customer_email,
            subject="We’ve received your request",
            body="Hello, we have received your complaint and assigned it to our team. We'll get back shortly."
        )

    return JSONResponse({"id": row.id, "decision": decision.model_dump()}, status_code=201)

@app.post("/triage/text")
def triage_text(text: str, subject: str | None = None):
    c = ComplaintIn(text=text, subject=subject, channel="api")
    decision = _triage(c)
    return decision

@app.get("/complaints")
def list_complaints(limit: int = 50):
    db: Session = SessionLocal()
    try:
        rows = db.query(ComplaintRow).order_by(ComplaintRow.id.desc()).limit(limit).all()
        out = []
        for r in rows:
            out.append({
                "id": r.id,
                "created_at": r.created_at.isoformat(),
                "customer_email": r.customer_email,
                "channel": r.channel,
                "subject": r.subject,
                "decision": r.decision,
            })
        return out
    finally:
        db.close()

@app.get("/complaints/{cid}")
def get_complaint(cid: int):
    db: Session = SessionLocal()
    try:
        r = db.query(ComplaintRow).filter(ComplaintRow.id == cid).first()
        if not r:
            raise HTTPException(404, "Not found")
        return {
            "id": r.id,
            "created_at": r.created_at.isoformat(),
            "customer_email": r.customer_email,
            "customer_name": r.customer_name,
            "channel": r.channel,
            "subject": r.subject,
            "text": r.text,
            "metadata": r.meta,
            "decision": r.decision,
        }
    finally:
        db.close()

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/submit", response_class=HTMLResponse)
def submit(request: Request):
    return templates.TemplateResponse("submit.html", {"request": request})
