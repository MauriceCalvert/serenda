"""Layer CS2 onto the rows ONE `.mid` import just wrote (operator request 2026-09-19).

The 3-voice sinfonia sweep (`subject_dcp_layered`) layers a third invertible line onto a whole
committed frame and CLEARS the folder it writes; an import must not clear anything, or the
operator's second imported subject would erase the first. So this drives the same per-survivor
task (`subject_dcp_pool.layer_one`) over this import's rows alone, with the same distances and
draw budget, and merges the result exactly as the 2-voice import does.
"""
import functools
import logging
from pathlib import Path

import yaml

from subject_generator.subject_dcp_frame import PRIZES_MANIFEST
from subject_generator.subject_dcp_import_write import IMPORT_STEM_PREFIX
from subject_generator.subject_dcp_layered import LAYERED_DISTANCES, LAYERED_DRAW_LIMIT
from subject_generator.subject_dcp_in_order import in_order
from subject_generator.subject_dcp_pool import layer_one
from subject_generator.subject_dcp_result_rank import rank_countersubjects
from subject_generator.subject_dcp_search import DcpSubjectResult

_logger: logging.Logger = logging.getLogger("dcp_subject_import")

# The rng seed base for an imported row's CS2 draw, the layered sweep's own convention.
_IMPORT_LAYER_SEED_BASE: int = 1000


def rows_of_import(*, frame_dir: Path, name: str, limit: int) -> list[dict]:
    """This import's top *limit* rows in the 2-voice imported frame, the population CS2 layers
    onto (0 = every row). A triple needs ONE countersubject, and the rows are ranked, so layering
    over the whole population multiplies solve time by rows the operator will never reach: 87 rows
    of one probe import took eight minutes and produced several hundred triples."""
    path: Path = frame_dir / PRIZES_MANIFEST
    assert path.is_file(), (
        f"no {PRIZES_MANIFEST} in {frame_dir}: import the subject at 2 voices first")
    manifest: dict = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    rows: list[dict] = [r for r in (manifest.get("subjects") or [])
                        if str(r.get("stem", "")).startswith(f"{IMPORT_STEM_PREFIX}_{name}_")]
    assert rows, (
        f"{path} holds no row of import {name!r} to layer CS2 onto; re-run the import at "
        f"2 voices, or check the name")
    return rows if limit <= 0 else rows[:limit]


def layer_row(
    index: int, *, rows: list[dict], metre: tuple[int, int], bars: int, harmonic_rhythm: str,
) -> tuple[int, list[DcpSubjectResult]]:
    """CS2 layered onto row *index* (a process-pool task: module-level, so it pickles)."""
    # restrike_max None: R1 caps the library sweep only; an imported pair's third line is exempt.
    return layer_one(
        _IMPORT_LAYER_SEED_BASE + index, rows[index], length_bars=bars, metre=metre,
        harmonic_rhythm=harmonic_rhythm, distances=LAYERED_DISTANCES,
        limit=LAYERED_DRAW_LIMIT, restrike_max=None, price_shadow=False)


def layer_import(
    *, frame_dir: Path, name: str, metre: tuple[int, int], bars: int, harmonic_rhythm: str,
    rows: int, workers: int = 1,
) -> tuple[int, list[DcpSubjectResult]]:
    """Every admitted TRIPLE over this import's rows, ranked per countersubject pair. Returns the
    candidate-triple tally beside them; empty survivors is an honest outcome, not an error --
    a subject and countersubject admitting no clean third line simply have none. The rows are
    independent, so they layer on *workers* processes, gathered in row order (the serial result)."""
    collected: int = 0
    survivors: list[DcpSubjectResult] = []
    picked: list[dict] = rows_of_import(frame_dir=frame_dir, name=name, limit=rows)
    task = functools.partial(layer_row, rows=picked, metre=metre, bars=bars,
                             harmonic_rhythm=harmonic_rhythm)
    for row, (pairs, admitted) in zip(picked, in_order(task=task, count=len(picked), workers=workers)):
        collected += pairs
        survivors.extend(admitted)
        _logger.info("row %s: %d candidate triple(s), %d admitted",
                     row.get("stem"), pairs, len(admitted))
    return collected, rank_countersubjects(results=survivors)
