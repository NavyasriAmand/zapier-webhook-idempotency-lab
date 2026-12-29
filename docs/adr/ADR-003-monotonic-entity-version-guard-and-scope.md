# ADR-003: Monotonic Entity Version Guard and Offline Scope

- **Status**: Accepted
- **Date**: 2026-12-29

## Context
Even with perfect idempotency-key deduplication, an out-of-order retry carrying a brand-new key for an older workflow stage (`version=1` arriving after `version=3`) regresses CRM/ERP state.

## Decision
Track `entity_latest_version` per entity and reject any delivery with `version < cur_ver` as `STALE_IGNORED`. Keep the ledger strictly offline and zero-dependency in Python stdlib + SQLite.

## Consequences
- Eliminates all 8 out-of-order state regressions on the retry-storm fixture without requiring external message brokers.
