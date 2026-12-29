"""Typed models for webhook deliveries and idempotency ledger outcomes."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class WebhookEvent:
    """Single inbound webhook delivery attempt."""

    event_key: str
    entity_id: str
    version: int
    received_min: int
    payload_json: str


@dataclass(frozen=True)
class DeliveryOutcome:
    """Deterministic ledger classification for one webhook delivery."""

    event_key: str
    entity_id: str
    received_min: int
    outcome: str
    reason: str


@dataclass(frozen=True)
class ReplaySummary:
    """Aggregated replay statistics comparing unprotected vs idempotent handling."""

    total_deliveries: int
    unique_events: int
    applied_count: int
    duplicates_suppressed: int
    payload_conflicts: int
    stale_ignored: int
    ttl_leaks: int
    unprotected_duplicate_side_effects: int
    unprotected_state_regressions: int
    duplicate_suppression_rate_pct: float
    outcomes: tuple[DeliveryOutcome, ...]
