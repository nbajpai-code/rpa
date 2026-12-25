"""Zero-dependency Unattended RPA Bot Queue & Resilience Health Auditor."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Sequence


@dataclass(frozen=True)
class BotQueueTelemetry:
    queue_name: str
    pending_items: int
    sla_max_pending: int
    processed_24h: int
    system_exceptions_24h: int
    idempotent_key_enabled: bool = True
    credential_age_days: int = 30


def audit_bot_queues(queues: Sequence[BotQueueTelemetry]) -> Dict[str, Any]:
    """Audit unattended RPA queues for backlog breaches, exception rate, idempotency, and credential age."""
    findings: List[Dict[str, str]] = []
    penalty = 0.0

    for q in queues:
        exc_rate = (q.system_exceptions_24h / max(q.processed_24h, 1)) * 100.0
        if q.pending_items > q.sla_max_pending:
            findings.append({"queue": q.queue_name, "severity": "high", "code": "BACKLOG_SLA_BREACH", "detail": f"Pending {q.pending_items} > SLA {q.sla_max_pending}"})
            penalty += 20.0
        if exc_rate > 5.0:
            findings.append({"queue": q.queue_name, "severity": "high", "code": "HIGH_EXCEPTION_RATE", "detail": f"System exception rate {exc_rate:.1f}% > 5.0%"})
            penalty += 20.0
        if not q.idempotent_key_enabled:
            findings.append({"queue": q.queue_name, "severity": "critical", "code": "NO_IDEMPOTENCY_KEY", "detail": "Queue retries lack idempotency key (duplicate transaction risk)"})
            penalty += 30.0
        if q.credential_age_days > 90:
            findings.append({"queue": q.queue_name, "severity": "medium", "code": "STALE_BOT_CREDENTIAL", "detail": f"Bot credential age {q.credential_age_days}d > 90d rotation policy"})
            penalty += 10.0

    score = max(0.0, round(100.0 - penalty, 2))
    core = {
        "queue_count": len(queues),
        "finding_count": len(findings),
        "health_score": score,
        "status": "HEALTHY" if score >= 85.0 and not any(f["severity"] == "critical" for f in findings) else "ATTENTION_REQUIRED",
        "findings": findings,
        "queues": [asdict(q) for q in queues],
    }
    canonical = json.dumps(core, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {**core, "attestation_sha256": hashlib.sha256(canonical).hexdigest()}


def sample_bot_queues() -> List[BotQueueTelemetry]:
    return [
        BotQueueTelemetry("ap_invoices", 18, 100, 1200, 14, True, 25),
        BotQueueTelemetry("hr_onboarding", 4, 50, 180, 1, True, 45),
    ]
