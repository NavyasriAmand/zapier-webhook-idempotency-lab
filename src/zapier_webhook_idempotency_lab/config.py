"""Policy settings for webhook idempotency enforcement."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class IdempotencyPolicy:
    """TTL, conflict detection, and out-of-order monotonic version settings."""

    ttl_minutes: int = 1440
    enforce_payload_hash: bool = True
    enforce_monotonic_version: bool = True

    def __post_init__(self) -> None:
        if self.ttl_minutes < 1:
            raise ValueError("ttl_minutes must be >= 1")
