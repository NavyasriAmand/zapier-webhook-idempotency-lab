"""Experiment 1: Unprotected webhook handler vs idempotent ledger under retry storm."""

from __future__ import annotations

import json
from pathlib import Path

from zapier_webhook_idempotency_lab import build_retry_storm_stream, replay_webhook_stream


def run_experiment() -> dict[str, object]:
    summary = replay_webhook_stream(build_retry_storm_stream())
    result = {
        "experiment": "exp1_unprotected_vs_idempotent",
        "total_deliveries": summary.total_deliveries,
        "unique_events": summary.unique_events,
        "applied_count": summary.applied_count,
        "duplicates_suppressed": summary.duplicates_suppressed,
        "payload_conflicts": summary.payload_conflicts,
        "stale_ignored": summary.stale_ignored,
        "unprotected_duplicate_side_effects": summary.unprotected_duplicate_side_effects,
        "unprotected_state_regressions": summary.unprotected_state_regressions,
        "duplicate_suppression_rate_pct": summary.duplicate_suppression_rate_pct,
    }
    out = Path("docs/experiments/exp1_unprotected_vs_idempotent.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(run_experiment(), indent=2))
