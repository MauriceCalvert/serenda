"""CLI generation helpers for the subject-writer demo entry point.

Split out of subject_writer.py under M008. main() stays in the facade; this
module holds the process-pool task and the seed/generation/output steps that
main delegates to. Pure size refactor -- each helper reproduces the original
statements verbatim, in order, with the same control flow.
"""
import logging
import os
import random
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

from common.domain import GeneratedSubjectPair, ResolvedBrief
from subject_generator.generate import generate
from subject_generator.subject_writer_midi import write_mid, write_note
from subject_generator.subject_writer_shared import AFFECTS_DIR, GENRES_DIR
from subject_generator.subject_writer_stats import write_stats
from subject_generator.subject_writer_yaml import write_yaml

logger = logging.getLogger(__name__)

_SEED_UPPER: int = 2**31 - 1


def _generate_one(
    seed: int,
    genre: str,
    affect: str,
    key: str | None,
) -> tuple[GeneratedSubjectPair, ResolvedBrief, int]:
    """Resolve a brief for one seed and generate its subject pair (process-pool task)."""
    # Lazy import: brief_resolver pulls in the composition_model registry,
    # whose strategies import this package -- a cycle at module load. This
    # helper is CLI/demo-only, so the local import keeps the library acyclic.
    from brief.brief_resolver import resolve
    brief_dict: dict = {"genre": genre, "affect": affect, "seed": seed}
    if key is not None:
        brief_dict["home_key"] = key
    brief: ResolvedBrief = resolve(
        genres_dir=GENRES_DIR,
        affects_dir=AFFECTS_DIR,
        brief=brief_dict,
    )
    return generate(brief=brief), brief, seed


def build_seeds(*, seed: int | None, n: int) -> list[int]:
    """Contiguous seeds from an explicit seed, or n random seeds."""
    if seed is not None:
        return [seed + i for i in range(n)]
    return [random.randint(0, _SEED_UPPER) for _ in range(n)]


def run_generation(
    *, seeds: list[int], genre: str, affect: str, key: str, workers_arg: int | None,
) -> list[tuple[GeneratedSubjectPair, ResolvedBrief, int]]:
    """Generate a subject pair per seed, parallelising over a bounded worker pool."""
    requested: int = workers_arg if workers_arg is not None else (os.cpu_count() or 1)
    workers: int = max(1, min(requested, len(seeds), os.cpu_count() or 1))
    assert workers >= 1, f"workers must be >= 1, got {workers}"
    task: partial = partial(
        _generate_one,
        genre=genre,
        affect=affect,
        key=key,
    )
    pairs_with_seeds: list[tuple[GeneratedSubjectPair, ResolvedBrief, int]]
    if workers == 1:
        pairs_with_seeds = [task(seed) for seed in seeds]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            pairs_with_seeds = list(pool.map(task, seeds))
    logger.info("Generated %d subjects with %d worker(s)", len(seeds), workers)
    return pairs_with_seeds


def write_outputs(
    *, pairs_with_seeds: list[tuple[GeneratedSubjectPair, ResolvedBrief, int]],
    affect: str, out: Path, tempo: int,
) -> None:
    """Write MIDI/.note (and YAML/stats when cell tables exist) for every pair."""
    for i, (pair, brief, seed) in enumerate(pairs_with_seeds):
        stem: str = f"{affect.lower()}_{brief.home_key}_{seed}_{i:02d}"
        write_mid(pair=pair, brief=brief, path=out / f"{stem}.mid", tempo_bpm=tempo)
        write_note(pair=pair, brief=brief, path=out / f"{stem}.note")
        if pair.cell_tables is not None:
            write_yaml(
                pair=pair,
                brief=brief,
                tables=pair.cell_tables,  # type: ignore[arg-type]
                path=out / f"{stem}.yaml",
            )
            write_stats(
                pair=pair,
                brief=brief,
                tables=pair.cell_tables,  # type: ignore[arg-type]
                path=out / f"{stem}.stats.txt",
            )
        logger.info(
            "[%02d] seed=%d deg=%s dur=%s",
            i, seed, pair.subject_degrees,
            [float(d) for d in pair.subject_durations],
        )
