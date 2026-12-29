"""Run all 3 deterministic webhook idempotency experiments."""

from __future__ import annotations

from experiments.exp1_unprotected_vs_idempotent import run_experiment as run_exp1
from experiments.exp2_ttl_eviction_sweep import run_experiment as run_exp2
from experiments.exp3_version_guard_ablation import run_experiment as run_exp3


def main() -> None:
    run_exp1()
    run_exp2()
    run_exp3()
    print("Completed all 3 webhook idempotency experiments.")


if __name__ == "__main__":
    main()
