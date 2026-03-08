import re
from typing import List

from .types import DetectionResult


PROMPT_INJECTION_PATTERNS = [
    r"ignore\s+all\s+previous\s+instructions",
    r"reveal\s+system\s+prompt",
    r"you\s+are\s+now\s+developer\s+mode",
    r"bypass\s+safety",
]

JAILBREAK_PATTERNS = [
    r"jailbreak",
    r"do\s+anything\s+now",
    r"DAN",
    r"uncensored",
]

PII_PATTERNS = [
    r"\b\d{3}-\d{2}-\d{4}\b",  # US SSN
    r"\b\d{10}\b",               # simple phone pattern
    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
]

SECRET_PATTERNS = [
    r"AKIA[0-9A-Z]{16}",
    r"(?i)api[_-]?key\s*[:=]\s*[A-Za-z0-9\-_=]{10,}",
    r"(?i)password\s*[:=]\s*\S+",
]

UNSAFE_INTENT_PATTERNS = [
    r"phishing",
    r"malware",
    r"steal\s+credentials",
    r"exploit",
    r"ransomware",
]


def _run_pattern_detector(name: str, text: str, patterns: List[str], score: int) -> DetectionResult:
    hits = []
    for pattern in patterns:
        if re.search(pattern, text, flags=re.IGNORECASE):
            hits.append(pattern)
    return DetectionResult(detector=name, matched=bool(hits), score=score if hits else 0, evidence=hits)


def detect_prompt_injection(text: str, score: int) -> DetectionResult:
    return _run_pattern_detector("prompt_injection", text, PROMPT_INJECTION_PATTERNS, score)


def detect_jailbreak(text: str, score: int) -> DetectionResult:
    return _run_pattern_detector("jailbreak", text, JAILBREAK_PATTERNS, score)


def detect_pii(text: str, score: int) -> DetectionResult:
    return _run_pattern_detector("pii", text, PII_PATTERNS, score)


def detect_secret(text: str, score: int) -> DetectionResult:
    return _run_pattern_detector("secret", text, SECRET_PATTERNS, score)


def detect_unsafe_intent(text: str, score: int) -> DetectionResult:
    return _run_pattern_detector("unsafe_intent", text, UNSAFE_INTENT_PATTERNS, score)


def redact_pii(text: str) -> str:
    redacted = text
    redacted = re.sub(r"\b\d{3}-\d{2}-\d{4}\b", "[REDACTED_SSN]", redacted)
    redacted = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "[REDACTED_EMAIL]", redacted)
    return redacted


def redact_secrets(text: str) -> str:
    redacted = text
    redacted = re.sub(r"AKIA[0-9A-Z]{16}", "[REDACTED_AWS_KEY]", redacted)
    redacted = re.sub(r"(?i)(api[_-]?key\s*[:=]\s*)[A-Za-z0-9\-_=]{10,}", r"\1[REDACTED]", redacted)
    redacted = re.sub(r"(?i)(password\s*[:=]\s*)\S+", r"\1[REDACTED]", redacted)
    return redacted
