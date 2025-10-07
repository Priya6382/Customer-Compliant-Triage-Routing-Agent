# Read-only ingestion of emails using Gmail API (OAuth). This is an EXAMPLE for batch import.
# Steps:
# 1) Create a Google Cloud project and enable Gmail API.
# 2) Download OAuth client credentials json as 'credentials.json' (path in .env).
# 3) On first run, a browser will ask for consent; token stored in 'token.json'.

from __future__ import print_function
import base64
from email import message_from_bytes
from typing import List, Dict
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import os, pickle
from .config import settings

SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def _get_service():
    creds = None
    token_path = settings.GOOGLE_TOKEN_FILE
    cred_path = settings.GOOGLE_CREDENTIALS_FILE

    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            from google.auth.transport.requests import Request
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(cred_path, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)

    service = build('gmail', 'v1', credentials=creds)
    return service

def fetch_unread(limit: int = 10) -> List[Dict]:
    svc = _get_service()
    results = svc.users().messages().list(userId='me', labelIds=['INBOX', 'UNREAD'], maxResults=limit).execute()
    messages = results.get('messages', [])
    out = []
    for m in messages:
        msg = svc.users().messages().get(userId='me', id=m['id'], format='raw').execute()
        raw = base64.urlsafe_b64decode(msg['raw'])
        em = message_from_bytes(raw)
        subj = em.get('Subject', '')
        frm = em.get('From', '')
        # Try to get body (simplified)
        payload = em.get_payload()
        if isinstance(payload, list) and payload and payload[0].get_payload():
            body = payload[0].get_payload()
        else:
            body = str(payload)
        out.append({
            "customer_email": frm,
            "customer_name": None,
            "channel": "email",
            "subject": subj,
            "text": body,
            "metadata": {"gmail_id": m['id']}
        })
    return out
