"""Tests for unattended RPA bot queue health auditor."""

from __future__ import annotations

from rpakit.queue_audit import BotQueueTelemetry, audit_bot_queues, sample_bot_queues


def test_healthy_bot_queues_score_100() -> None:
    report = audit_bot_queues(sample_bot_queues())
    assert report["health_score"] == 100.0
    assert report["status"] == "HEALTHY"
    assert len(report["attestation_sha256"]) == 64


def test_unhealthy_queue_flags_idempotency_and_backlog() -> None:
    bad = [BotQueueTelemetry("wire_transfers", 300, 100, 200, 30, False, 120)]
    report = audit_bot_queues(bad)
    codes = {f["code"] for f in report["findings"]}
    assert {"BACKLOG_SLA_BREACH", "HIGH_EXCEPTION_RATE", "NO_IDEMPOTENCY_KEY", "STALE_BOT_CREDENTIAL"}.issubset(codes)
    assert report["status"] == "ATTENTION_REQUIRED"
