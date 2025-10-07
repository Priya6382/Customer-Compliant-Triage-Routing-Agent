from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    CATEGORY_LABELS: str = "refund request,billing issue,delivery delay,product defect,technical problem,account access,subscription cancellation,feature request,feedback,other"
    SLA_HOURS_LOW: int = 72
    SLA_HOURS_MEDIUM: int = 24
    SLA_HOURS_HIGH: int = 8
    SLA_HOURS_URGENT: int = 2

    CLASSIC_MODEL_DIR: str = ""

    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASS: str = ""
    SMTP_FROM: str = ""

    SLACK_WEBHOOK_URL: str = ""

    GOOGLE_CREDENTIALS_FILE: str = "credentials.json"
    GOOGLE_TOKEN_FILE: str = "token.json"

    class Config:
        env_file = ".env"

settings = Settings()

CATEGORY_LIST: List[str] = [c.strip() for c in settings.CATEGORY_LABELS.split(",") if c.strip()]
SLA_MAP_HOURS = {
    "low": settings.SLA_HOURS_LOW,
    "medium": settings.SLA_HOURS_MEDIUM,
    "high": settings.SLA_HOURS_HIGH,
    "urgent": settings.SLA_HOURS_URGENT,
}
