"""Experiment 2: Idempotency TTL window sweep from 5 minutes to 1440 minutes."""

from __future__ import annotations

import json
from pathlib import Path

from zapier_webhook_idempotency_lab import (
    IdempotencyPolicy,
    build_retry_storm_stream,
    replay_webhook_stream,
)


def run_experiment() -> dict[str, object]:
    events = build_retry_storm_stream()
    sweep = []
    for ttl in (5, 15, 60, 180, 360, 1440):
        s = replay_webhook_stream(events, IdempotencyPolicy(ttl_minutes=ttl))
        sweep.append(
            {
                "ttl_minutes": ttl,
                "ttl_leaks": s.ttl_leaks,
                "duplicates_suppressed": s.duplicates_suppressed,
                "suppression_rate_pct": s.duplicate_suppression_rate_pct,
            }
        )
    result = {
        "experiment": "exp2_ttl_eviction_sweep",
        "ttl_5m_leaks": sweep[0]["ttl_leaks"],
        "ttl_60m_leaks": sweep[2]["ttl_leaks"],
        "ttl_180m_leaks": sweep[3]["ttl_leaks"],
        "zero_leak_ttl_floor_min": next(r["ttl_minutes"] for r in sweep if r["ttl_leaks"] == 0),
        "sweep": sweep,
    }
    out = Path("docs/experiments/exp2_ttl_eviction_sweep.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(run_experiment(), indent=2))
