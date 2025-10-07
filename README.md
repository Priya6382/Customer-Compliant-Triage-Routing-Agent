# Customer Complaint Triage & Routing Agent — Starter Kit

A minimal, end-to-end project that ingests complaints (email/webhook), classifies category (zero-shot),
scores priority (sentiment + rules), suggests routing, sends optional acknowledgements, and monitors SLAs.

## 1) Quick Start

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your values
uvicorn app.main:app --reload
```

Open: http://127.0.0.1:8000/docs for interactive API.

## 2) What’s inside

- `app/main.py` — FastAPI app with endpoints:
  - `POST /ingest/webhook`  (ingest a complaint payload from chat/form)
  - `POST /triage/text`     (triage a raw text)
  - `GET /complaints`       (list stored complaints)
  - `GET /complaints/{id}`  (retrieve a complaint & decision)
- `app/nlp.py` — Zero‑shot category classification + sentiment; simple metadata extraction.
- `app/priority.py` — Severity scoring using sentiment & keywords.
- `app/routing.py` — Maps categories → team/queue; escalation hooks.
- `app/notify.py` — Optional SMTP ack + Slack webhook notifications.
- `app/sla.py` — APScheduler job to escalate items violating SLAs.
- `app/ingest/gmail_ingest.py` — Example Gmail fetcher (read‑only) using Gmail API (OAuth).
- `scripts/train_classifier.py` — Optional classic ML training (TF‑IDF + LinearSVC).
- `scripts/batch_triage_csv.py` — Triage a CSV (column: `text`) and write decisions.
- `data/sample_complaints.csv` — Toy data for quick checks.

## 3) Environment variables (`.env`)

- `CATEGORY_LABELS` — Comma‑separated categories (default set provided).
- `SLA_HOURS_LOW`, `SLA_HOURS_MEDIUM`, `SLA_HOURS_HIGH`, `SLA_HOURS_URGENT` — SLA targets.
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`, `SMTP_FROM` — For acks (optional).
- `SLACK_WEBHOOK_URL` — For escalations (optional).

Gmail (optional):
- `GOOGLE_CREDENTIALS_FILE` — Path to OAuth credentials JSON (e.g., `credentials.json`).
- `GOOGLE_TOKEN_FILE` — Path to store token (e.g., `token.json`).

## 4) Zero‑shot vs. Classic ML
By default, the service uses **zero‑shot classification** (no training).  
If you have labeled data, run `scripts/train_classifier.py` to train and save a classic model.
Then point `CLASSIC_MODEL_DIR` in `.env` to that folder; `app/nlp.py` will load it.

## 5) SLA Monitor
`app/sla.py` starts a background scheduler on app startup (configurable).  
Escalations are sent to Slack/webhook if configured; otherwise logged.

## 6) Security & Credentials
Never commit real credentials. Use `.env` and secrets management in production.
