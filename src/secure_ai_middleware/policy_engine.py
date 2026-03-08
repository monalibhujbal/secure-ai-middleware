import json
from pathlib import Path
from typing import Any, Dict


def load_policy(path: str = "config/security_policy.json") -> Dict[str, Any]:
    policy_path = Path(path)
    if not policy_path.exists():
        raise FileNotFoundError(f"Policy file not found: {path}")
    return json.loads(policy_path.read_text(encoding="utf-8"))


def decide(risk_score: int, policy: Dict[str, Any]) -> str:
    challenge_threshold = policy["risk_thresholds"]["challenge"]
    block_threshold = policy["risk_thresholds"]["block"]

    if risk_score >= block_threshold:
        return "block"
    if risk_score >= challenge_threshold:
        return "challenge"
    return "allow"
