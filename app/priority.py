from typing import Dict, Any, Tuple
from .config import SLA_MAP_HOURS

SEVERITY_KEYWORDS = {
    "urgent": ["fraud", "hacked", "lawsuit", "legal", "chargeback", "account locked"],
    "high":   ["refund", "damaged", "double charged", "not delivered", "broken", "lost"],
    "medium": ["delay", "late", "slow", "bug", "error", "crash"],
}

def compute_priority(sentiment: str, extracted: Dict[str, Any]) -> Tuple[str, float, int]:
    # Base score by sentiment
    base = {"negative": 0.8, "neutral": 0.5, "positive": 0.2}.get(sentiment, 0.5)
    # Keyword boost
    boost = 0.0
    flags = extracted.get("flags", [])
    for level, kws in SEVERITY_KEYWORDS.items():
        for kw in kws:
            if kw in flags:
                if level == "urgent": boost = max(boost, 0.5)
                elif level == "high": boost = max(boost, 0.3)
                elif level == "medium": boost = max(boost, 0.15)
    score = min(1.0, base + boost)
    # Map to discrete priority
    if score >= 0.75:
        priority = "urgent"
    elif score >= 0.6:
        priority = "high"
    elif score >= 0.4:
        priority = "medium"
    else:
        priority = "low"
    sla_hours = SLA_MAP_HOURS[priority]
    return priority, score, sla_hours
