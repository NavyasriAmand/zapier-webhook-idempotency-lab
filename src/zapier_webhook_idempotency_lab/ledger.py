"""Deterministic idempotency ledger with TTL eviction, hash checks, and version guards."""

from __future__ import annotations

import hashlib

from .config import IdempotencyPolicy
from .models import DeliveryOutcome, ReplaySummary, WebhookEvent


def _digest(payload: str) -> str:
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def replay_webhook_stream(
    events: list[WebhookEvent],
    policy: IdempotencyPolicy | None = None,
) -> ReplaySummary:
    """Replay a webhook delivery stream and measure duplicate, conflict, and stale handling."""
    if not events:
        raise ValueError("events must not be empty")
    active = policy or IdempotencyPolicy()

    seen_keys_ever: set[str] = set()
    active_ledger: dict[str, tuple[str, int]] = {}
    entity_latest_version: dict[str, int] = {}
    unprotected_latest_version: dict[str, int] = {}

    applied = 0
    suppressed = 0
    conflicts = 0
    stale = 0
    ttl_leaks = 0
    unprot_dupes = 0
    unprot_regressions = 0
    outcomes: list[DeliveryOutcome] = []

    for ev in events:
        # Track naive unprotected behavior
        if ev.event_key in seen_keys_ever:
            unprot_dupes += 1
        prev_u_ver = unprotected_latest_version.get(ev.entity_id, -1)
        if ev.version < prev_u_ver:
            unprot_regressions += 1
        unprotected_latest_version[ev.entity_id] = ev.version

        # Evict expired TTL entries before checking ledger
        expired = [
            k for k, (_, stored_min) in active_ledger.items()
            if (ev.received_min - stored_min) > active.ttl_minutes
        ]
        for k in expired:
            del active_ledger[k]

        payload_hash = _digest(ev.payload_json)
        if ev.event_key in active_ledger:
            stored_hash, _ = active_ledger[ev.event_key]
            if active.enforce_payload_hash and stored_hash != payload_hash:
                conflicts += 1
                outcomes.append(
                    DeliveryOutcome(
                        ev.event_key, ev.entity_id, ev.received_min,
                        "PAYLOAD_CONFLICT", "Same idempotency key reused with mutated payload.",
                    )
                )
            else:
                suppressed += 1
                outcomes.append(
                    DeliveryOutcome(
                        ev.event_key, ev.entity_id, ev.received_min,
                        "DUPLICATE_SUPPRESSED", "Exact duplicate suppressed within TTL window.",
                    )
                )
            seen_keys_ever.add(ev.event_key)
            continue

        # Check if key was seen before but evicted due to short TTL
        is_ttl_leak = ev.event_key in seen_keys_ever
        seen_keys_ever.add(ev.event_key)

        cur_ver = entity_latest_version.get(ev.entity_id, -1)
        if active.enforce_monotonic_version and ev.version < cur_ver:
            stale += 1
            outcomes.append(
                DeliveryOutcome(
                    ev.event_key, ev.entity_id, ev.received_min,
                    "STALE_IGNORED", f"Out-of-order version {ev.version} < latest {cur_ver}.",
                )
            )
            continue

        if is_ttl_leak:
            ttl_leaks += 1
            outcomes.append(
                DeliveryOutcome(
                    ev.event_key, ev.entity_id, ev.received_min,
                    "TTL_LEAK_APPLIED", "Duplicate re-applied after TTL eviction.",
                )
            )
        else:
            applied += 1
            outcomes.append(
                DeliveryOutcome(
                    ev.event_key, ev.entity_id, ev.received_min,
                    "APPLIED", "New event applied and recorded in ledger.",
                )
            )
        active_ledger[ev.event_key] = (payload_hash, ev.received_min)
        entity_latest_version[ev.entity_id] = max(cur_ver, ev.version)

    total_dupes = suppressed + conflicts + ttl_leaks
    supp_rate = (
        round(((suppressed + conflicts) / total_dupes) * 100.0, 1) if total_dupes > 0 else 100.0
    )

    return ReplaySummary(
        total_deliveries=len(events),
        unique_events=len(seen_keys_ever),
        applied_count=applied,
        duplicates_suppressed=suppressed,
        payload_conflicts=conflicts,
        stale_ignored=stale,
        ttl_leaks=ttl_leaks,
        unprotected_duplicate_side_effects=unprot_dupes,
        unprotected_state_regressions=unprot_regressions,
        duplicate_suppression_rate_pct=supp_rate,
        outcomes=tuple(outcomes),
    )
