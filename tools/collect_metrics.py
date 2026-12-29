"""Aggregate verified test, coverage, and experiment receipts into docs/metrics.json."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path


def main() -> None:
    repo = Path(__file__).resolve().parents[1]
    cov = json.loads((repo / "coverage.json").read_text(encoding="utf-8"))
    junit = ET.parse(repo / "junit.xml").getroot()
    e1 = json.loads(
        (repo / "docs/experiments/exp1_unprotected_vs_idempotent.json").read_text(encoding="utf-8")
    )
    e2 = json.loads(
        (repo / "docs/experiments/exp2_ttl_eviction_sweep.json").read_text(encoding="utf-8")
    )
    e3 = json.loads(
        (repo / "docs/experiments/exp3_version_guard_ablation.json").read_text(encoding="utf-8")
    )

    metrics = {
        "tests_total": int(junit.attrib["tests"]),
        "coverage_line_pct": float(cov["totals"]["percent_covered"]),
        "covered_statements": int(cov["totals"]["covered_lines"]),
        "total_statements": int(cov["totals"]["num_statements"]),
        "total_deliveries": int(e1["total_deliveries"]),
        "applied_count": int(e1["applied_count"]),
        "duplicates_suppressed": int(e1["duplicates_suppressed"]),
        "payload_conflicts": int(e1["payload_conflicts"]),
        "stale_ignored": int(e1["stale_ignored"]),
        "unprotected_duplicate_side_effects": int(e1["unprotected_duplicate_side_effects"]),
        "unprotected_state_regressions": int(e1["unprotected_state_regressions"]),
        "duplicate_suppression_rate_pct": float(e1["duplicate_suppression_rate_pct"]),
        "ttl_5m_leaks": int(e2["ttl_5m_leaks"]),
        "ttl_60m_leaks": int(e2["ttl_60m_leaks"]),
        "zero_leak_ttl_floor_min": int(e2["zero_leak_ttl_floor_min"]),
        "stale_leaked_without_guard": int(e3["stale_leaked_without_guard"]),
    }
    (repo / "docs/metrics.json").write_text(
        json.dumps(metrics, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Wrote {len(metrics)} verified metrics to docs/metrics.json.")


if __name__ == "__main__":
    main()
