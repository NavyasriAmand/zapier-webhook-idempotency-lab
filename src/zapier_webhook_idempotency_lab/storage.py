"""SQLite persistence for webhook idempotency replay runs."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from .models import ReplaySummary


def save_replay_sqlite(summary: ReplaySummary, db_path: Path, run_id: str) -> None:
    """Persist ReplaySummary and outcomes into SQLite using sql/schema.sql and sql/views.sql."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    repo_root = Path(__file__).resolve().parents[2]
    schema_sql = (repo_root / "sql" / "schema.sql").read_text(encoding="utf-8")
    views_sql = (repo_root / "sql" / "views.sql").read_text(encoding="utf-8")

    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema_sql)
        conn.executescript(views_sql)
        conn.execute("DELETE FROM webhook_outcomes WHERE run_id = ?", (run_id,))
        conn.execute("DELETE FROM webhook_runs WHERE run_id = ?", (run_id,))
        conn.execute(
            """
            INSERT INTO webhook_runs (
                run_id, total_deliveries, applied_count, duplicates_suppressed,
                payload_conflicts, stale_ignored, ttl_leaks, created_utc
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                summary.total_deliveries,
                summary.applied_count,
                summary.duplicates_suppressed,
                summary.payload_conflicts,
                summary.stale_ignored,
                summary.ttl_leaks,
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        conn.executemany(
            """
            INSERT INTO webhook_outcomes (
                run_id, event_key, entity_id, outcome, event_ts_min
            ) VALUES (?, ?, ?, ?, ?)
            """,
            [
                (run_id, o.event_key, o.entity_id, o.outcome, o.received_min)
                for o in summary.outcomes
            ],
        )
        conn.commit()
