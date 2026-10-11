"""How many processes a compose batch keeps busy, split out of ``compose_run`` (M008): the SEED pool, one compose per
seed. (The woven seed's substitute-walk pool nested inside it went with the substitute walk, plan_execute.md S7.3.)
"""
import os


def batch_workers(*, requested: int, seeds: int) -> int:
    """The seed pool's size: --workers (0 = one per seed), never more than the seeds or the cpu count."""
    return max(1, min(requested if requested > 0 else seeds, seeds, os.cpu_count() or 1))

