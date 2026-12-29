# ADR-001: SHA-256 Payload Hash Conflict Detection

- **Status**: Accepted
- **Date**: 2026-12-29

## Context
Webhook automation tools (Zapier, Power Automate, CRM connectors) sometimes reuse an idempotency key when an upstream bug retries a mutated payload. Blindly suppressing on key alone hides silent data corruption.

## Decision
Store a deterministic 16-hex-character SHA-256 payload digest alongside every active idempotency key and classify key reuse with a mismatched digest as `PAYLOAD_CONFLICT` (failing CI with exit code `2`).

## Consequences
- Exact retries are safely suppressed (`DUPLICATE_SUPPRESSED`), while mutated replays are surfaced immediately for engineering triage.
