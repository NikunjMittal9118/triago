import re
import hashlib
import spacy

nlp = spacy.load("en_core_web_sm")

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")
PHONE_RE = re.compile(r"\b\d{10}\b")
API_KEY_RE = re.compile(r"(api_key|secret|sk-[A-Za-z0-9-_]{20,})", re.IGNORECASE)
AADHAAR_RE = re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b")  # naive Aadhaar
PAN_RE = re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b")     # PAN format

def canonicalize(text: str) -> str:
    t = " ".join(text.split())
    return t.strip().lower()

def prompt_hash(text: str) -> str:
    c = canonicalize(text)
    return hashlib.sha256(c.encode()).hexdigest()

def scan_text(text: str):
    tags = []
    risky = False
    if EMAIL_RE.search(text):
        tags.append("email")
        risky = True
    if PHONE_RE.search(text):
        tags.append("phone")
        risky = True
    if API_KEY_RE.search(text):
        tags.append("api_key")
        risky = True
    if AADHAAR_RE.search(text):
        tags.append("aadhaar")
        risky = True
    if PAN_RE.search(text):
        tags.append("pan")
        risky = True

    doc = nlp(text)
    ents = [ent.label_ for ent in doc.ents]
    if ents:
        tags.append("ner")

    return {
        "risky": risky,
        "tags": list(dict.fromkeys(tags)),
        "prompt_hash": prompt_hash(text),
        "canonical": canonicalize(text)
    }
