"""Deterministic webhook retry-storm and clean delivery stream fixtures."""

from __future__ import annotations

from .models import WebhookEvent


def build_retry_storm_stream() -> list[WebhookEvent]:
    """Return 120 webhook deliveries across 60 unique events with retries, conflicts, and delays."""
    events: list[WebhookEvent] = []
    # 60 unique workflow events across 20 CRM deals (3 sequential versions each)
    for idx in range(60):
        deal = f"deal-{(idx % 20) + 1:02d}"
        ver = (idx // 20) + 1
        ts = idx * 4
        key = f"evt-{idx + 1:03d}"
        payload = f'{{"deal":"{deal}","stage":{ver},"amount":{(idx + 1) * 250}}}'
        events.append(WebhookEvent(key, deal, ver, ts, payload))

    # 36 rapid duplicate retries within 15 minutes
    for idx in range(36):
        deal = f"deal-{(idx % 20) + 1:02d}"
        ver = (idx // 20) + 1
        ts = (idx * 4) + 10
        key = f"evt-{idx + 1:03d}"
        payload = f'{{"deal":"{deal}","stage":{ver},"amount":{(idx + 1) * 250}}}'
        events.append(WebhookEvent(key, deal, ver, ts, payload))

    # 12 delayed webhook retries arriving 180 minutes later on latest version (tests TTL window)
    for idx in range(40, 52):
        deal = f"deal-{(idx % 20) + 1:02d}"
        ver = (idx // 20) + 1
        ts = (idx * 4) + 180
        key = f"evt-{idx + 1:03d}"
        payload = f'{{"deal":"{deal}","stage":{ver},"amount":{(idx + 1) * 250}}}'
        events.append(WebhookEvent(key, deal, ver, ts, payload))

    # 4 payload-hash conflicts (same idempotency key, mutated dollar amount)
    for idx in range(4):
        deal = f"deal-{(idx % 20) + 1:02d}"
        ver = 1
        ts = (idx * 4) + 25
        key = f"evt-{idx + 1:03d}"
        mutated = f'{{"deal":"{deal}","stage":{ver},"amount":999999}}'
        events.append(WebhookEvent(key, deal, ver, ts, mutated))

    # 8 out-of-order stale events (new key, older version arriving after version 3)
    for idx in range(8):
        deal = f"deal-{idx + 1:02d}"
        events.append(
            WebhookEvent(
                f"evt-stale-{idx + 1:02d}",
                deal,
                1,
                320 + idx,
                f'{{"deal":"{deal}","stage":1,"amount":100}}',
            )
        )

    events.sort(key=lambda e: (e.received_min, e.event_key))
    return events


def build_clean_delivery_stream() -> list[WebhookEvent]:
    """Return 10 strictly ordered, unique webhook deliveries with zero conflicts."""
    return [
        WebhookEvent(f"clean-{i:02d}", f"deal-{i:02d}", 1, i * 5, f'{{"id":{i}}}')
        for i in range(1, 11)
    ]
