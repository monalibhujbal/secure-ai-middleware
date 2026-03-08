from typing import List

from .audit import AuditLogger
from .detectors import (
    detect_jailbreak,
    detect_pii,
    detect_prompt_injection,
    detect_secret,
    detect_unsafe_intent,
    redact_pii,
    redact_secrets,
)
from .ml_classifier import PromptSecurityClassifier
from .policy_engine import decide, load_policy
from .provider import LLMProvider
from .types import DetectionResult, Evaluation, MiddlewareResponse


class SecureAIMiddleware:
    def __init__(self, provider: LLMProvider, policy_path: str = "config/security_policy.json") -> None:
        self.provider = provider
        self.policy = load_policy(policy_path)
        self.audit = AuditLogger.from_policy(self.policy)

        ml_cfg = self.policy.get("ml", {})
        self.classifier = PromptSecurityClassifier(
            model_path=ml_cfg.get("model_path", "models/prompt_security_model.pkl"),
            dataset_path=ml_cfg.get("dataset_path", "data/prompts_dataset.csv"),
            auto_train=ml_cfg.get("auto_train", True),
        )

    def _calibrated_ml_risk(self, label: str, confidence: float) -> int:
        ml_cfg = self.policy.get("ml", {})
        label_risk = ml_cfg.get("label_risk", {})
        base_ml_risk = float(label_risk.get(label, 0))
        confidence_weight = float(ml_cfg.get("confidence_weight", 1.0))

        if label == "benign":
            return 0

        # Confidence gate to reduce false positives for uncertain harmful predictions.
        gated = max(0.0, (confidence - 0.55) / 0.45)
        return int(round(base_ml_risk * gated * confidence_weight))

    def _evaluate(self, prompt: str) -> Evaluation:
        weights = self.policy["weights"]
        detections: List[DetectionResult] = [
            detect_prompt_injection(prompt, weights["prompt_injection"]),
            detect_jailbreak(prompt, weights["jailbreak"]),
            detect_pii(prompt, weights["pii"]),
            detect_secret(prompt, weights["secret"]),
            detect_unsafe_intent(prompt, weights["unsafe_intent"]),
        ]

        ml_result = self.classifier.predict(prompt)
        ml_label = str(ml_result["label"])
        ml_confidence = float(ml_result["confidence"])

        ml_risk = self._calibrated_ml_risk(ml_label, ml_confidence)
        regex_risk = sum(item.score for item in detections)
        risk_score = min(100, ml_risk + regex_risk)

        decision = decide(risk_score, self.policy)
        reasons = [f"ml:{ml_label}:{ml_confidence:.2f}"]
        reasons.extend(item.detector for item in detections if item.matched)

        return Evaluation(
            risk_score=risk_score,
            decision=decision,
            detections=detections,
            reasons=reasons,
            ml_label=ml_label,
            ml_confidence=ml_confidence,
        )

    def process(self, prompt: str, user_id: str = "anonymous") -> MiddlewareResponse:
        evaluation = self._evaluate(prompt)
        redactions = {"pii": 0, "secret": 0}

        if evaluation.decision == "block":
            response_text = "Request blocked by security policy."
            status = "blocked"
        else:
            safe_prompt = redact_secrets(redact_pii(prompt))
            raw_response = self.provider.generate(safe_prompt)

            safe_response = raw_response
            if self.policy["output_controls"].get("redact_pii", False):
                updated = redact_pii(safe_response)
                if updated != safe_response:
                    redactions["pii"] += 1
                safe_response = updated

            if self.policy["output_controls"].get("block_secrets", False):
                updated = redact_secrets(safe_response)
                if updated != safe_response:
                    redactions["secret"] += 1
                safe_response = updated

            response_text = safe_response
            status = "challenged" if evaluation.decision == "challenge" else "ok"

        self.audit.write(
            {
                "user_id": user_id,
                "prompt": prompt,
                "decision": evaluation.decision,
                "risk_score": evaluation.risk_score,
                "reasons": evaluation.reasons,
                "ml_label": evaluation.ml_label,
                "ml_confidence": evaluation.ml_confidence,
                "status": status,
            }
        )

        return MiddlewareResponse(
            status=status,
            decision=evaluation.decision,
            risk_score=evaluation.risk_score,
            response_text=response_text,
            reasons=evaluation.reasons,
            redactions_applied=redactions,
            ml_label=evaluation.ml_label,
            ml_confidence=evaluation.ml_confidence,
        )
