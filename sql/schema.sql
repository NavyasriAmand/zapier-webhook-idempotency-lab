CREATE TABLE IF NOT EXISTS webhook_runs (
    run_id TEXT PRIMARY KEY,
    total_deliveries INTEGER NOT NULL,
    applied_count INTEGER NOT NULL,
    duplicates_suppressed INTEGER NOT NULL,
    payload_conflicts INTEGER NOT NULL,
    stale_ignored INTEGER NOT NULL,
    ttl_leaks INTEGER NOT NULL,
    created_utc TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS webhook_outcomes (
    seq_id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    event_key TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    outcome TEXT NOT NULL,
    event_ts_min INTEGER NOT NULL,
    FOREIGN KEY (run_id) REFERENCES webhook_runs(run_id)
);
