"""Verify that every metric in docs/metrics.json appears verbatim in README.md."""

from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> int:
    repo = Path(__file__).resolve().parents[1]
    m = json.loads((repo / "docs/metrics.json").read_text(encoding="utf-8"))
    readme = (repo / "README.md").read_text(encoding="utf-8")

    expected: dict[str, list[str]] = {
        "tests_total": [f"{m['tests_total']} tests"],
        "coverage_line_pct": [f"{m['coverage_line_pct']:.2f}%"],
        "covered_statements": [f"{m['covered_statements']}/{m['total_statements']}"],
        "total_statements": [f"{m['covered_statements']}/{m['total_statements']}"],
        "total_deliveries": [f"{m['total_deliveries']} webhook"],
        "applied_count": [f"{m['applied_count']} unique"],
        "duplicates_suppressed": [f"{m['duplicates_suppressed']} duplicates"],
        "payload_conflicts": [f"{m['payload_conflicts']} payload"],
        "stale_ignored": [f"{m['stale_ignored']} stale"],
        "unprotected_duplicate_side_effects": [
            f"{m['unprotected_duplicate_side_effects']} duplicate"
        ],
        "unprotected_state_regressions": [f"{m['unprotected_state_regressions']} state"],
        "duplicate_suppression_rate_pct": [f"{m['duplicate_suppression_rate_pct']}%"],
        "ttl_5m_leaks": [f"{m['ttl_5m_leaks']} leaks"],
        "ttl_60m_leaks": [f"{m['ttl_60m_leaks']} leaks"],
        "zero_leak_ttl_floor_min": [f"{m['zero_leak_ttl_floor_min']} minutes"],
        "stale_leaked_without_guard": [f"{m['stale_leaked_without_guard']} stale"],
    }
    errors = [
        f"Metric '{k}'={m[k]} not matched in README.md ({pats})"
        for k, pats in expected.items()
        if not any(p in readme for p in pats)
    ]
    docs = [
        "README.md",
        "CHANGELOG.md",
        "docs/adr/ADR-001-sha256-payload-hash-conflict-detection.md",
        "docs/adr/ADR-002-ttl-eviction-floor-for-delayed-webhook-retries.md",
        "docs/adr/ADR-003-monotonic-entity-version-guard-and-scope.md",
    ]
    for d in docs:
        if not (repo / d).exists():
            errors.append(f"Missing required document: {d}")
    if errors:
        print("README number verification FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"README receipts verified: all {len(expected)} metrics matched and {len(docs)} docs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
