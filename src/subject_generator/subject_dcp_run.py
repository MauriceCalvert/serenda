"""Orchestrator for the DCP subject sweep (tools/dcp_subject_search.py facade).

Builds the sweep units (seeds or enumerated skeletons), runs the streaming
pool with an incremental manifest rewrite, writes the top-N demo files and the
final manifest, and logs the capability summary. Split out of the CLI facade
under M008; the pool executor lives in subject_dcp_pool.
"""
import logging
from functools import partial
from pathlib import Path

from subject_generator.subject_dcp_pool import (
    capability_counts,
    configure_logging,
    enumerate_sweep_skeletons,
    run_pool,
    search_one,
    set_solve_parallelism,
)
from subject_generator.subject_dcp_report import write_dcp_manifest
from subject_generator.subject_dcp_search import DcpSubjectResult
from subject_generator.subject_dcp_stats import prepend_dcp_summary
from subject_generator.subject_writer_midi import write_mid, write_note
from subject_generator.subject_writer_stats import write_stats
from subject_generator.subject_writer_yaml import write_yaml

_logger: logging.Logger = logging.getLogger("dcp_subject_search")

MANIFEST_NAME: str = "dcp_search_results.yaml"


def _build_units(
    *, skeletons: bool, genre: str, affect: str | None, key: str,
    seeds_arg: int, seed_base: int, max_units: int,
) -> tuple[list[int], list[tuple[str, ...] | None], int | None]:
    """The sweep units: one per enumerated skeleton (--skeletons) or a seed
    range. Returns (seeds, skeleton_args, skeletons_enumerated), capped to
    *max_units* when > 0."""
    if skeletons:
        skels: list[tuple[str, ...]] = enumerate_sweep_skeletons(
            genre=genre, affect=affect, key=key,
        )
        _logger.info("skeleton mode: %d distinct harmonic skeletons enumerated",
                     len(skels))
        seeds: list[int] = list(range(len(skels)))
        skeleton_args: list[tuple[str, ...] | None] = list(skels)
        enumerated: int | None = len(skels)
    else:
        seeds = list(range(seed_base, seed_base + seeds_arg))
        skeleton_args = [None] * len(seeds)
        enumerated = None
    if max_units > 0:
        seeds, skeleton_args = seeds[:max_units], skeleton_args[:max_units]
        _logger.info("capped to the first %d unit(s)", len(seeds))
    return seeds, skeleton_args, enumerated


def _write_survivor(
    *, result: DcpSubjectResult, stem: str, out: Path, tempo: int,
) -> None:
    """The subject_writer output family for one survivor."""
    write_mid(pair=result.pair, brief=result.brief,
              path=out / f"{stem}.mid", tempo_bpm=tempo)
    write_note(pair=result.pair, brief=result.brief, path=out / f"{stem}.note")
    assert result.pair.cell_tables is not None, (
        "cascade output always carries cell tables; a pair without them "
        "did not come from _try_candidate"
    )
    write_yaml(pair=result.pair, brief=result.brief,
               tables=result.pair.cell_tables, path=out / f"{stem}.yaml")
    stats_path: Path = out / f"{stem}.stats.txt"
    write_stats(pair=result.pair, brief=result.brief,
                tables=result.pair.cell_tables, path=stats_path)
    # Lead the .stats.txt with the DCP verdict (octave/tenth/twelfth) and the
    # valid strettos -- the catalogue's actual subject-level result.
    prepend_dcp_summary(result=result, stats_path=stats_path)


def _write_top_n(
    *, ranked: list[DcpSubjectResult], n: int, out: Path, tempo: int,
) -> list[str]:
    """Write demo files for the top-*n* ranked survivors PLUS every prize
    (all-three AND stretto) regardless of rank -- the rarest find is never left
    unrendered. Return the stem per survivor ("" for those neither in the top-n
    nor a prize). Prizes get a `prize_` stem so their files stand out."""
    stems: list[str] = []
    for i, result in enumerate(ranked):
        if i >= n and not result.is_prize:
            stems.append("")
            continue
        prefix: str = "prize" if result.is_prize else "dcp"
        stem: str = f"{prefix}_{result.pair.home_key}_{result.seed}_{i:02d}"
        _write_survivor(result=result, stem=stem, out=out, tempo=tempo)
        stems.append(stem)
    return stems


def run_search(
    *, genre: str, affect: str | None, key: str, seeds: int, seed_base: int,
    n: int, tempo: int, out: Path, workers: int, log_file: Path | None,
    skeletons: bool, max_units: int, manifest_limit: int,
) -> None:
    """Run the whole sweep: build units, stream the pool with incremental
    manifest writes, then write the top-N demos and the final manifest."""
    configure_logging(log_file=log_file)
    unit_seeds, skeleton_args, enumerated = _build_units(
        skeletons=skeletons, genre=genre, affect=affect, key=key,
        seeds_arg=seeds, seed_base=seed_base, max_units=max_units,
    )
    set_solve_parallelism(workers=workers)
    out.mkdir(parents=True, exist_ok=True)
    manifest_path: Path = out / MANIFEST_NAME

    def _rewrite(ranked: list[DcpSubjectResult], pairs: int) -> None:
        write_dcp_manifest(
            results=ranked, stems=[""] * len(ranked), seeds=unit_seeds,
            pairs_collected=pairs, path=manifest_path,
            skeletons_enumerated=enumerated, list_limit=manifest_limit,
        )

    task = partial(search_one, genre=genre, affect=affect, key=key)
    pairs_collected, ranked = run_pool(
        seeds=unit_seeds, skeleton_args=skeleton_args, task=task,
        workers=workers, log_file=log_file, rewrite_manifest=_rewrite,
    )
    stems: list[str] = _write_top_n(ranked=ranked, n=n, out=out, tempo=tempo)
    write_dcp_manifest(
        results=ranked, stems=stems, seeds=unit_seeds,
        pairs_collected=pairs_collected, path=manifest_path,
        skeletons_enumerated=enumerated, list_limit=manifest_limit,
    )
    tenth, twelfth, stretto = capability_counts(ranked)
    prizes: int = sum(1 for r in ranked if r.is_prize)
    _logger.info(
        "DONE: %d pairs collected, %d invertible (%d @tenth, %d @twelfth, "
        "%d stretto, %d PRIZE all-three+stretto), demos written to %s",
        pairs_collected, len(ranked), tenth, twelfth, stretto, prizes, out,
    )
