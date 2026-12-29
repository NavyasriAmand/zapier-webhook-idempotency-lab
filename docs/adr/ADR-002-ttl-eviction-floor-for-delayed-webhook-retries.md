# ADR-002: TTL Eviction Floor for Delayed Webhook Retries

- **Status**: Accepted
- **Date**: 2026-12-29

## Context
Short idempotency cache TTLs (5 to 60 minutes) silently evict keys before exponential backoff queues finish redelivering delayed webhooks.

## Decision
Model explicit TTL eviction in `replay_webhook_stream` and default `ttl_minutes` to `1440` (24 hours), well above the `180 minutes` zero-leak floor measured in Experiment 2.

## Consequences
- Teams can size Redis/SQLite idempotency retention empirically rather than guessing.
