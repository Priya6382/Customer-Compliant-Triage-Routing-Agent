from typing import List, Tuple

# Simple mapping; adjust to your org
TEAM_MAP = {
    "refund request": "Billing & Refunds Queue",
    "billing issue": "Billing & Refunds Queue",
    "delivery delay": "Logistics Queue",
    "product defect": "Quality Control Queue",
    "technical problem": "Tech Support Queue",
    "account access": "Account Ops Queue",
    "subscription cancellation": "Retention Team",
    "feature request": "Product Management",
    "feedback": "Support General",
    "other": "Support General",
}

def choose_route(categories: List[str]) -> str:
    for c in categories:
        if c in TEAM_MAP:
            return TEAM_MAP[c]
    return "Support General"
