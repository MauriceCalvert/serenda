"""How many processes a compose batch keeps busy, split out of ``compose_run`` (M008).

Two pools nest: the SEED pool (one compose per seed) and, inside each woven seed, its SUBSTITUTE-WALK pool
(``driver_weave_walk``, plan_fidelity_spec.md S33). The walk's share is the machine's workers over the seed pool, so
a batch never keeps more than ``MACHINE_WORKERS`` busy unless the caller names the counts.
"""
import os

from common.constants import MACHINE_WORKERS


def batch_workers(*, requested: int, seeds: int) -> int:
    """The seed pool's size: --workers (0 = one per seed), never more than the seeds or the cpu count."""
    return max(1, min(requested if requested > 0 else seeds, seeds, os.cpu_count() or 1))


def walk_workers(*, requested: int, seed_workers: int) -> int:
    """Each seed's substitute-walk pool (``driver_weave_walk``): --walk-workers, or (0) the machine's workers shared
    out over the seed pool, so a batch never keeps more than ``MACHINE_WORKERS`` processes busy."""
    assert requested >= 0, f"--walk-workers must be 0 (share the machine's workers) or a count, got {requested}"
    return requested if requested > 0 else max(1, MACHINE_WORKERS // seed_workers)
