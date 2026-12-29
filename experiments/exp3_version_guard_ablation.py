"""Experiment 3: Monotonic version guard ablation preventing out-of-order state regressions."""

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
    with_guard = replay_webhook_stream(events, IdempotencyPolicy(enforce_monotonic_version=True))
    without_guard = replay_webhook_stream(
        events, IdempotencyPolicy(enforce_monotonic_version=False)
    )
    result = {
        "experiment": "exp3_version_guard_ablation",
        "unprotected_state_regressions": with_guard.unprotected_state_regressions,
        "stale_blocked_with_guard": with_guard.stale_ignored,
        "stale_leaked_without_guard": without_guard.applied_count - with_guard.applied_count,
        "applied_with_guard": with_guard.applied_count,
        "applied_without_guard": without_guard.applied_count,
    }
    out = Path("docs/experiments/exp3_version_guard_ablation.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    print(json.dumps(run_experiment(), indent=2))
