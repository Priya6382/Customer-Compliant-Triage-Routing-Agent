from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class ComplaintIn(BaseModel):
    customer_email: Optional[str] = None
    customer_name: Optional[str] = None
    channel: str = Field(default="web")
    subject: Optional[str] = None
    text: str
    metadata: Optional[Dict[str, Any]] = None

class TriageDecision(BaseModel):
    categories: List[str]
    categories_confidence: List[float]
    sentiment: str
    sentiment_score: float
    priority: str
    priority_score: float
    route_to: str
    sla_hours: int
    extracted: Dict[str, Any] = {}

class Complaint(BaseModel):
    id: int
    created_at: datetime
    complaint: ComplaintIn
    decision: TriageDecision
