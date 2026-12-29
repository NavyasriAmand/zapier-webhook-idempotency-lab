"""Property-named unit tests for webhook idempotency ledger, SQLite, and CLI."""

from __future__ import annotations

import io
import json
import sqlite3
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from zapier_webhook_idempotency_lab import (
    IdempotencyPolicy,
    WebhookEvent,
    build_clean_delivery_stream,
    build_retry_storm_stream,
    replay_webhook_stream,
)
from zapier_webhook_idempotency_lab.cli import main as cli_main
from zapier_webhook_idempotency_lab.storage import save_replay_sqlite


class TestWebhookIdempotencyLedger(unittest.TestCase):
    def test_retry_storm_suppresses_duplicates_flags_conflicts_and_blocks_stale(self) -> None:
        summary = replay_webhook_stream(build_retry_storm_stream())
        self.assertEqual(summary.total_deliveries, 120)
        self.assertEqual(summary.applied_count, 60)
        self.assertEqual(summary.duplicates_suppressed, 48)
        self.assertEqual(summary.payload_conflicts, 4)
        self.assertEqual(summary.stale_ignored, 8)
        self.assertEqual(summary.ttl_leaks, 0)
        self.assertEqual(summary.duplicate_suppression_rate_pct, 100.0)

    def test_short_ttl_causes_duplicate_ttl_leaks(self) -> None:
        short = replay_webhook_stream(
            build_retry_storm_stream(), IdempotencyPolicy(ttl_minutes=60)
        )
        self.assertGreater(short.ttl_leaks, 0)
        self.assertLess(short.duplicate_suppression_rate_pct, 100.0)

    def test_empty_events_and_invalid_ttl_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            replay_webhook_stream([])
        with self.assertRaises(ValueError):
            IdempotencyPolicy(ttl_minutes=0)

    def test_clean_stream_applies_all_with_zero_faults(self) -> None:
        summary = replay_webhook_stream(build_clean_delivery_stream())
        self.assertEqual(summary.applied_count, 10)
        self.assertEqual(summary.payload_conflicts, 0)
        self.assertEqual(summary.ttl_leaks, 0)

    def test_disabling_hash_and_version_guards_changes_classification(self) -> None:
        events = [
            WebhookEvent("k1", "d1", 2, 1, '{"v":2}'),
            WebhookEvent("k1", "d1", 2, 5, '{"v":99}'),
            WebhookEvent("k2", "d1", 1, 10, '{"v":1}'),
        ]
        relaxed = replay_webhook_stream(
            events,
            IdempotencyPolicy(enforce_payload_hash=False, enforce_monotonic_version=False),
        )
        self.assertEqual(relaxed.payload_conflicts, 0)
        self.assertEqual(relaxed.stale_ignored, 0)
        self.assertEqual(relaxed.applied_count, 2)

    def test_sqlite_storage_and_cli_exit_codes(self) -> None:
        summary = replay_webhook_stream(build_retry_storm_stream())
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "wh.db"
            save_replay_sqlite(summary, db, "run-1")
            with sqlite3.connect(db) as conn:
                row = conn.execute(
                    "SELECT applied_count, payload_conflicts FROM webhook_runs WHERE run_id='run-1'"
                ).fetchone()
                v_rows = conn.execute(
                    "SELECT outcome, delivery_count FROM v_webhook_outcomes_summary"
                ).fetchall()
            self.assertEqual(row, (60, 4))
            self.assertGreater(len(v_rows), 0)

        buf = io.StringIO()
        with redirect_stdout(buf):
            code = cli_main(["--stream", "storm"])
        self.assertEqual(code, 2)
        self.assertIn("Conflicts: 4", buf.getvalue())

        buf_json = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "cli.db"
            with redirect_stdout(buf_json):
                c_ok = cli_main(
                    ["--stream", "storm", "--json", "--allow-faults", "--sqlite", str(db)]
                )
            self.assertEqual(c_ok, 0)
            self.assertEqual(json.loads(buf_json.getvalue())["applied_count"], 60)
            self.assertTrue(db.exists())

        buf_clean = io.StringIO()
        with redirect_stdout(buf_clean):
            c_clean = cli_main(["--stream", "clean", "--json"])
        self.assertEqual(c_clean, 0)


if __name__ == "__main__":
    unittest.main()
