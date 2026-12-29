"""CLI for webhook idempotency ledger replay and CI gating."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .config import IdempotencyPolicy
from .fixtures import build_clean_delivery_stream, build_retry_storm_stream
from .ledger import replay_webhook_stream
from .storage import save_replay_sqlite


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="webhook-idempotency-lab",
        description="Deterministic webhook idempotency ledger and retry-storm simulator.",
    )
    parser.add_argument("--stream", choices=["storm", "clean"], default="storm")
    parser.add_argument("--ttl-min", type=int, default=1440)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--sqlite", type=Path, default=None)
    parser.add_argument("--allow-faults", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    events = (
        build_clean_delivery_stream() if args.stream == "clean" else build_retry_storm_stream()
    )
    summary = replay_webhook_stream(events, IdempotencyPolicy(ttl_minutes=args.ttl_min))

    if args.sqlite is not None:
        save_replay_sqlite(summary, args.sqlite, run_id=f"cli-{args.stream}")

    payload = {
        "total_deliveries": summary.total_deliveries,
        "unique_events": summary.unique_events,
        "applied_count": summary.applied_count,
        "duplicates_suppressed": summary.duplicates_suppressed,
        "payload_conflicts": summary.payload_conflicts,
        "stale_ignored": summary.stale_ignored,
        "ttl_leaks": summary.ttl_leaks,
        "unprotected_duplicate_side_effects": summary.unprotected_duplicate_side_effects,
        "unprotected_state_regressions": summary.unprotected_state_regressions,
        "duplicate_suppression_rate_pct": summary.duplicate_suppression_rate_pct,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(
            f"Deliveries: {summary.total_deliveries} | Applied: {summary.applied_count} | "
            f"Suppressed: {summary.duplicates_suppressed} | Conflicts: {summary.payload_conflicts}"
        )
        print(
            f"Stale ignored: {summary.stale_ignored} | TTL leaks: {summary.ttl_leaks} | "
            f"Unprotected dupes: {summary.unprotected_duplicate_side_effects}"
        )

    if (summary.payload_conflicts > 0 or summary.ttl_leaks > 0) and not args.allow_faults:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
