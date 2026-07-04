import re
import spacy
from datetime import datetime

# Load spaCy model safely
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("⚠ en_core_web_sm not found, using blank model")
    nlp = spacy.blank("en")

MEDICAL_KEYWORDS = [
    "diabetes", "hypertension", "asthma", "cancer", "patient",
    "prescription", "blood pressure", "covid", "allergy", "heart disease"
]

PATTERNS = {
    "Email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "Phone": r"(?<!\d)[6-9]\d{9}(?!\d)",
    "Aadhaar": r"\b\d{4}\s?\d{4}\s?\d{4}\b",
    "PAN": r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
    "Passport": r"\b[A-Z][0-9]{7}\b",
    "Credit Card": r"(?<!\d)\d{16}(?!\d)",
    "IFSC": r"\b[A-Z]{4}0[A-Z0-9]{6}\b",
    "Driving Licence": r"\b[A-Z]{2}[0-9]{13}\b",
    "Date": r"\b(0[1-9]|[12][0-9]|3[01])[/-](0[1-9]|1[0-2])[/-](19|20)\d{2}\b",
    "Time": r"\b(?:[01]?\d|2[0-3]):[0-5]\d\b",
    "Age": r"\bage\s*[:=]?\s*(\d{1,3})\b"
}

UPI_PATTERN = r"\b[A-Za-z0-9._-]+@(oksbi|okicici|okhdfcbank|ybl|ibl|axl|paytm)\b"

LABEL_MAP = {
    "PERSON": "Person Name",
    "ORG": "Organization",
    "GPE": "Location",
    "LOC": "Location",
    "DATE": "Date",
    "TIME": "Time"
}


def detect_sensitive_entities(text):
    entities = []
    seen = set()

    # Regex-based detection
    for label, pattern in PATTERNS.items():
        for match in re.finditer(pattern, text):
            value = match.group()
            key = (label, value)
            if key not in seen:
                entities.append({"type": label, "value": value})
                seen.add(key)

    # Email collection
    emails = set(re.findall(PATTERNS["Email"], text))

    # UPI detection
    for match in re.finditer(UPI_PATTERN, text):
        value = match.group()
        if value not in emails:
            key = ("UPI", value)
            if key not in seen:
                entities.append({"type": "UPI", "value": value})
                seen.add(key)

    # spaCy NER
    doc = nlp(text)
    for ent in doc.ents:
        entity_type = LABEL_MAP.get(ent.label_, ent.label_)
        value = ent.text.strip()
        key = (entity_type, value)
        if key not in seen:
            entities.append({"type": entity_type, "value": value})
            seen.add(key)

    # Medical Information
    text_lower = text.lower()
    for keyword in MEDICAL_KEYWORDS:
        if keyword.lower() in text_lower:
            key = ("Medical Information", keyword)
            if key not in seen:
                entities.append({"type": "Medical Information", "value": keyword})
                seen.add(key)

    return entities


def get_current_datetime():
    """
    Returns the current system date and time.
    """
    now = datetime.now()
    return {
        "date": now.strftime("%d-%m-%Y"),
        "time": now.strftime("%H:%M:%S")
    }
