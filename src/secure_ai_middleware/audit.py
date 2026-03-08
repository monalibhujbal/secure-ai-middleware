import hashlib
import hmac
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict


class AuditLogger:
    """Append-only JSONL log with hash chaining and HMAC integrity."""

    def __init__(self, log_path: str = "audit_log.jsonl", hmac_key: str = "dev-only-demo-key") -> None:
        self.log_path = Path(log_path)
        self.hmac_key = hmac_key.encode("utf-8")
        self._last_hash = self._read_last_hash()

    @classmethod
    def from_policy(cls, policy: Dict[str, Any], log_path: str = "audit_log.jsonl") -> "AuditLogger":
        audit_cfg = policy.get("audit", {})
        key_env = audit_cfg.get("hmac_key_env", "MIDDLEWARE_HMAC_KEY")
        default_key = audit_cfg.get("default_hmac_key", "dev-only-demo-key")
        hmac_key = os.getenv(key_env, default_key)
        return cls(log_path=log_path, hmac_key=hmac_key)

    def _read_last_hash(self) -> str:
        if not self.log_path.exists():
            return "GENESIS"
        last_line = ""
        with self.log_path.open("r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    last_line = line
        if not last_line:
            return "GENESIS"
        data = json.loads(last_line)
        return data.get("entry_hash", "GENESIS")

    def write(self, event: Dict[str, Any]) -> Dict[str, Any]:
        enriched = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "prev_hash": self._last_hash,
            **event,
        }
        payload = json.dumps(enriched, sort_keys=True)
        entry_hash = hashlib.sha256(payload.encode("utf-8")).hexdigest()
        entry_hmac = hmac.new(self.hmac_key, payload.encode("utf-8"), hashlib.sha256).hexdigest()
        enriched["entry_hash"] = entry_hash
        enriched["entry_hmac"] = entry_hmac

        with self.log_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(enriched) + "\n")

        self._last_hash = entry_hash
        return enriched
