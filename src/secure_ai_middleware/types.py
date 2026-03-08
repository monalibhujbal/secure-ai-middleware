from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class DetectionResult:
    detector: str
    matched: bool
    score: int
    evidence: List[str] = field(default_factory=list)


@dataclass
class Evaluation:
    risk_score: int
    decision: str
    detections: List[DetectionResult]
    reasons: List[str]
    ml_label: str
    ml_confidence: float


@dataclass
class MiddlewareResponse:
    status: str
    decision: str
    risk_score: int
    response_text: str
    reasons: List[str]
    redactions_applied: Dict[str, int]
    ml_label: str
    ml_confidence: float
