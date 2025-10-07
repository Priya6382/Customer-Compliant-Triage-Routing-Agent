from typing import List, Dict, Any, Tuple
import re
from transformers import pipeline
from bs4 import BeautifulSoup
from .config import CATEGORY_LIST, settings
import os

# Lazy init global pipelines to avoid reload overhead
_zero_shot = None
_sentiment = None

def get_zero_shot():
    global _zero_shot
    if _zero_shot is None:
        # Using an MNLI model for zero-shot
        _zero_shot = pipeline("zero-shot-classification", model="facebook/bart-large-mnli")
    return _zero_shot

def get_sentiment():
    global _sentiment
    if _sentiment is None:
        _sentiment = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english")
    return _sentiment

def clean_text(text: str) -> str:
    # remove HTML and extra whitespace
    text = BeautifulSoup(text, "html.parser").get_text(" ")
    text = re.sub(r"\s+", " ", text).strip()
    return text

ORDER_RE = re.compile(r"(?:order|txn|invoice)[\s:#-]*([A-Z0-9-]{6,})", re.IGNORECASE)

def extract_metadata(subject: str, text: str) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    if subject:
        m = ORDER_RE.search(subject)
        if m:
            out["order_id"] = m.group(1)
    m = ORDER_RE.search(text or "")
    if m:
        out["order_id"] = m.group(1)
    # simple keyword flags
    flags = []
    for kw in ["refund", "double charged", "broken", "damaged", "delay", "late", "cancel", "fraud", "hacked"]:
        if re.search(rf"\b{re.escape(kw)}\b", (subject or "") + " " + (text or ""), re.IGNORECASE):
            flags.append(kw)
    if flags:
        out["flags"] = list(sorted(set(flags)))
    return out

def classify_categories(text: str, labels: List[str]) -> Tuple[List[str], List[float]]:
    z = get_zero_shot()
    res = z(text, candidate_labels=labels, multi_label=True)
    # sort by score desc
    pairs = sorted(zip(res["labels"], res["scores"]), key=lambda x: x[1], reverse=True)
    # keep top-2 (configurable)
    top = pairs[:2] if len(pairs) >= 2 else pairs
    cats, conf = zip(*top) if top else ([], [])
    return list(cats), list(conf)

def analyze_sentiment(text: str) -> Tuple[str, float]:
    s = get_sentiment()
    result = s(text)[0]
    label = result["label"].lower()
    score = float(result["score"])
    # Normalize to ["negative","neutral","positive"]
    if label.startswith("neg"):
        return "negative", score
    elif label.startswith("pos"):
        return "positive", score
    else:
        return "neutral", score
