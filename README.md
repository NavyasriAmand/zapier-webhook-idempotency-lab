<p align="center">
  <img src="docs/banner.svg" alt="Zapier Webhook Idempotency Lab Banner" width="100%" />
</p>

# zapier-webhook-idempotency-lab

Deterministic webhook idempotency ledger, SHA-256 payload-hash conflict detector, and retry-storm simulator for workflow automations in zero-dependency Python.

[![CI](https://github.com/NavyasriAmand/zapier-webhook-idempotency-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/NavyasriAmand/zapier-webhook-idempotency-lab/actions/workflows/ci.yml)
[![Python 3.11-3.13](https://img.shields.io/badge/python-3.11%20%7C%203.12%20%7C%203.13-384031)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-CE9EC8)](LICENSE)
[![GitHub Pages](https://img.shields.io/badge/docs-Interactive%20Explorer-384031)](https://navyasriamand.github.io/zapier-webhook-idempotency-lab/)

## The Structural Impossibility

Webhook automation platforms (Zapier, Power Automate, CRM/ERP connectors) guarantee at-least-once delivery, never exactly-once execution. When downstream endpoints time out or return 5xx responses, exponential retry storms replay identical events minutes or hours later, occasionally reuse keys with mutated payloads, and deliver older workflow stages out of order. Without an idempotency ledger, payload-hash check, and monotonic version guard, teams suffer duplicate invoices, double notifications, and silent state regressions.

`zapier-webhook-idempotency-lab` simulates realistic retry storms deterministically in pure Python, proving exact duplicate suppression, TTL retention floors, and out-of-order state protection offline.

## The Uncomfortable Numbers

Every figure below is machine-checked against `docs/metrics.json` on every CI run via `tools/check_numbers.py`:

| Metric | Verified Value | Source Receipt |
| :--- | :---: | :--- |
| Property-named test suite | **6 tests** (0 failures) | `tools/run_tests.py` |
| Executable line coverage | **100.00%** (122/122 statements) | `coverage.json` |
| Retry-storm stream size | **120 webhook** deliveries (60 unique applied) | `exp1_unprotected_vs_idempotent.json` |
| Unprotected duplicate side-effects | **52 duplicate** executions | `exp1_unprotected_vs_idempotent.json` |
| Idempotent duplicates suppressed | **48 duplicates** (**100.0%** suppression) | `exp1_unprotected_vs_idempotent.json` |
| Payload-hash conflicts isolated | **4 payload** hash conflicts caught | `exp1_unprotected_vs_idempotent.json` |
| Out-of-order regressions blocked | **8 stale** events ignored (8 state regressions prevented) | `exp3_version_guard_ablation.json` |
| Short-TTL leakage (5m / 60m) | **52 leaks** at 5m, **12 leaks** at 60m | `exp2_ttl_eviction_sweep.json` |
| Zero-leakage TTL floor | **180 minutes** (3 hours) | `exp2_ttl_eviction_sweep.json` |

## Quickstart

```bash
# Run full offline verification (hygiene, AST lint, 6 tests + coverage, README receipts)
make verify

# Windows verification
verify.bat

# Replay retry-storm fixture (exits 2 on payload conflicts/TTL leaks; add --allow-faults for exit 0)
PYTHONPATH=src python3 -m zapier_webhook_idempotency_lab.cli --allow-faults

# Emit JSON summary and persist audit tables + SQL views to SQLite
PYTHONPATH=src python3 -m zapier_webhook_idempotency_lab.cli --json --allow-faults --sqlite reports/wh.db

# Replay clean ordered stream (exits 0 with zero faults)
PYTHONPATH=src python3 -m zapier_webhook_idempotency_lab.cli --stream clean --json
```

## Claim 1: Unprotected Handlers Execute 52 Duplicate Side-Effects Under a 120-Event Storm

Across **120 webhook** deliveries representing **60 unique** workflow transitions, an unprotected webhook endpoint executes **52 duplicate** side-effects and suffers **8 state** regressions. With a 24-hour idempotency ledger, SHA-256 payload digest verification, and monotonic entity versioning enabled:

| Outcome Classification | Count | Operational Meaning |
| :--- | :---: | :--- |
| `APPLIED` | **60** | First-seen valid workflow transitions applied exactly once |
| `DUPLICATE_SUPPRESSED` | **48** | Exact retries safely ignored within TTL window |
| `PAYLOAD_CONFLICT` | **4** | Reused idempotency keys with mutated dollar amounts blocked |
| `STALE_IGNORED` | **8** | Late out-of-order deliveries prevented from regressing entity state |
| `TTL_LEAK_APPLIED` | **0** | Zero duplicates leaked at 1440-minute retention |

## Claim 2: 60-Minute Caches Leak 12 Delayed Retries; Zero-Leakage Floor Is 180 Minutes

Sweeping `ttl_minutes` from 5 minutes to 1440 minutes proves that short-lived Redis caches fail silently under exponential backoff: a 5-minute TTL causes **52 leaks** and a 60-minute TTL still causes **12 leaks** when 3-hour delayed retries arrive. Zero leakage requires at least **180 minutes**:

| TTL Window | Duplicates Suppressed | TTL Leaks | Suppression Rate |
| :---: | :---: | :---: | :---: |
| 5 min | 0 | **52** | 0.0% |
| 15 min | 36 | **16** | 69.2% |
| 60 min | 36 | **12** | 76.9% |
| 180 min | 48 | **0** | 100.0% |
| 360 min | 48 | **0** | 100.0% |
| 1440 min | 48 | **0** | 100.0% |

## Claim 3: Disabling Monotonic Version Guards Leaks 8 Out-of-Order State Regressions

Idempotency keys alone cannot block late events that carry a new delivery key for an older workflow stage. Ablating `enforce_monotonic_version` proves that disabling the version guard allows **8 stale** events to overwrite newer deal stages (`applied_count` jumps from 60 to 68), whereas enabling it blocks all **8 stale** regressions cleanly.

## The Bug the Measurement Found

During initial test design (`v0.1.0`), delayed 180-minute retries targeted early `version=1` events, which were already superseded by `version=3` transitions before they arrived. As a result, the monotonic version guard masked 60-minute TTL eviction and reported `0` TTL leaks. Commit `286dfd9` updated the delayed retry fixture to target latest-version (`version=3`) events, isolating true TTL eviction (`12` leaks at 60m) from version-regression protection.

## Architecture

<p align="center">
  <img src="docs/architecture.svg" alt="Webhook Idempotency Lab Architecture" width="100%" />
</p>

1. **Stream Ingestion (`models.py`, `fixtures.py`)**: Models inbound webhook envelopes (`event_key`, `entity_id`, `version`, `received_min`, `payload_json`).
2. **TTL + SHA-256 Ledger (`ledger.py`)**: Evicts expired keys, compares 16-hex SHA-256 payload digests, and isolates `PAYLOAD_CONFLICT` vs `DUPLICATE_SUPPRESSED`.
3. **Monotonic Version Guard (`ledger.py`)**: Tracks `entity_latest_version` per entity to reject `STALE_IGNORED` regressions.
4. **CI Gate & SQLite Audit (`cli.py`, `storage.py`, `sql/`)**: Returns exit code `2` on conflicts or TTL leaks and exports `webhook_runs`, `webhook_outcomes`, and `v_webhook_outcomes_summary`.

## Evidence & Interactive Explorer

<p align="center">
  <img src="docs/evidence/webhook_idempotency_overview.png" alt="Webhook Idempotency Evidence" width="100%" />
</p>

Launch the **interactive glassmorphic explorer** (live Retry-Storm & TTL simulator, Claim tabs, Light/Dark mode toggle) at [GitHub Pages](https://navyasriamand.github.io/zapier-webhook-idempotency-lab/).

## What This Cannot Measure

- **Network transport authentication (HMAC signatures)**: Signature verification happens at the API gateway layer upstream of the idempotency ledger.
- **Distributed multi-region race conditions**: Simultaneous sub-millisecond arrivals across two regions require a transactional unique constraint (`INSERT ... ON CONFLICT DO NOTHING`) in Postgres/DynamoDB.
- **Downstream partial failures**: Atomically pairing ledger writes with external API calls requires an outbox pattern.

## Layout, Exit Codes, and Reproduction

```text
zapier-webhook-idempotency-lab/
├── src/zapier_webhook_idempotency_lab/  # config, models, ledger, fixtures, storage, cli
├── tests/                               # 6 property-named unit & SQLite tests
├── experiments/                         # 3 deterministic retry-storm & TTL experiments
├── sql/                                 # schema.sql + views.sql for SQLite audit exports
├── tools/                               # hygiene, AST lint, coverage, receipts, visuals, Pages
├── docs/                                # ADRs, metrics.json, SVG diagrams, evidence PNG, Pages
├── Makefile / verify.bat                # cross-platform offline verification entrypoints
└── .github/workflows/ci.yml             # Python 3.11-3.13 CI matrix with coverage summary
```

| CLI Exit Code | Meaning |
| :---: | :--- |
| `0` | Stream replayed with zero payload conflicts and zero TTL leaks (or `--allow-faults` supplied). |
| `2` | One or more `PAYLOAD_CONFLICT` or `TTL_LEAK_APPLIED` faults detected. |

## Tech Stack & Architecture Decisions

| Layer | Choice | Rationale |
| :--- | :--- | :--- |
| Runtime | Python 3.11-3.13 stdlib | Zero external dependencies; deterministic replay anywhere. |
| Persistence | SQLite + SQL views | Portable single-file audit ledger for automation operations. |
| Verification | AST lint + `trace` coverage + `check_numbers.py` | Prevents README drift and guarantees reproducible receipts. |

- [ADR-001: SHA-256 Payload Hash Conflict Detection](docs/adr/ADR-001-sha256-payload-hash-conflict-detection.md)
- [ADR-002: TTL Eviction Floor for Delayed Webhook Retries](docs/adr/ADR-002-ttl-eviction-floor-for-delayed-webhook-retries.md)
- [ADR-003: Monotonic Entity Version Guard and Offline Scope](docs/adr/ADR-003-monotonic-entity-version-guard-and-scope.md)
- [CHANGELOG.md](CHANGELOG.md)

## The Pivot & Future Work

Natural extensions for production automation teams: Zapier/Power Automate webhook JSONL log ingestion, PostgreSQL `ON CONFLICT` adapter for multi-worker consumers, and dead-letter queue (DLQ) replay tooling for `PAYLOAD_CONFLICT` inspection.
