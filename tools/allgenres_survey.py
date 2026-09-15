"""The per-genre worker behind tools/allgenres.py: compose, render, prune.

Split from allgenres.py (finding #0216, M008): the CLI keeps the argument wall,
the genre enumeration and the summary; the survey engine -- the queued task, its
outcome, the single-worker pool and the intermediate prune -- lives here.
Behaviour-preserving: the CLI imports these unchanged.

Imported by allgenres.py as a flat sibling: a script's own directory is
sys.path[0], so `import allgenres_survey` needs no path setup. That also puts
this module on the spawned worker's path, which is how `run_genre` unpickles
there. The engine imports below resolve from the checkout's editable install.
"""

import logging
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import NamedTuple

from common.constants import HUMANISATION_DEFAULT_PROFILE
from driver import compose
from publisher.brief_dump import dump_brief
from publisher.render import render_flac

_logger: logging.Logger = logging.getLogger("allgenres")

# Cap BLAS to one thread per process before the pool spawns (numpy/OpenBLAS would
# otherwise size a core-count thread pool and exhaust the paging file, WinError
# 1455). setdefault so an operator's own override wins. Matches genresamples.py.
_BLAS_THREAD_VARS: tuple[str, ...] = (
    "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
)

# Intermediates pruned once the .flac is rendered, so the delivered folder holds
# only the six artifacts (.flac/.mid/.pdf/.note/.trace/.brief): the humanised MIDI and
# the .ly/.mxl engraving sources, plus the .rpp REAPER project the FLAC render
# clones next to its output, are the pruned intermediates. The .brief is the resolved
# brief, kept (SOP: full bundles reproduce their run).
_PRUNE_SUFFIXES: tuple[str, ...] = (".human.mid", ".ly", ".mxl", ".rpp")

# One worker: the FLAC render shells out to REAPER, which is single-instance, so
# genres cannot render concurrently.
_MAX_WORKERS: int = 1

# How much of a failure's first line is worth keeping in the summary row.
_REASON_CHARS: int = 180


class Task(NamedTuple):
    """One genre queued for compose+render in the worker (picklable primitives)."""

    genre: str
    seed: int
    out_dir: str
    bars: int
    home_key: str | None
    consort_default: str
    annotate: bool
    flac: bool


class Outcome(NamedTuple):
    """The survey result for one genre. ``status`` is the falsifiable verdict."""

    genre: str
    seed: int
    status: str          # "ok" | "no_flac" | "failed"
    detail: str
    out_dir: str


def _prune_intermediates(note_path: Path) -> None:
    """Delete the .human.mid / .ly / .mxl intermediates beside ``note_path`` so the
    folder holds only the five deliverables. Defensive: skip any that are absent."""
    base: str = note_path.name[: -len(".note")]
    for suffix in _PRUNE_SUFFIXES:
        p: Path = note_path.with_name(base + suffix)
        if p.exists():
            p.unlink()


def run_genre(task: Task) -> Outcome:
    """Compose one genre, render its FLAC, prune the intermediates. Runs in a worker
    process; a compose/render failure RAISES and the parent records a failed outcome
    (L001: the resilience lives in the parent via future.exception, no try/except).
    Deterministic per seed."""
    out_dir: Path = Path(task.out_dir)
    brief: dict = {"genre": task.genre, "seed": task.seed}
    if task.home_key is not None:
        brief["home_key"] = task.home_key
    result = compose(
        brief_dict=brief, output_dir=out_dir, total_bars=task.bars,
        humanise_profile=HUMANISATION_DEFAULT_PROFILE,
        notation=True, annotate=task.annotate, pdf=True,
    )
    assert result.note_path is not None and result.human_mid_path is not None, (
        f"{task.genre}: compose wrote no .note / .human.mid to render"
    )
    # The resolved brief joins the delivered folder (SOP: full bundles carry the .brief);
    # _prune_intermediates never touches it (.brief is not a _PRUNE_SUFFIXES member).
    dump_brief(result.brief, result.note_path.with_suffix(".brief"),
               drawn_subject=result.drawn_subject)
    errors: int = sum(1 for f in result.faults if f.severity == "error")
    pdf: str = "ok" if result.pdf_path is not None else "MISSING"
    body: str = (
        f"{result.plan.total_bars} bars, {len(result.notes)} notes, "
        f"{errors} err, pdf={pdf}"
    )
    if not task.flac:
        _prune_intermediates(result.note_path)
        return Outcome(task.genre, task.seed, "no_flac", f"{body} (flac skipped)", str(out_dir))

    consort: str = result.brief.consort or task.consort_default
    render_flac(
        human_mid=result.human_mid_path,
        out_flac=result.note_path.with_suffix(".flac"),
        consort=consort,
    )
    _prune_intermediates(result.note_path)
    return Outcome(task.genre, task.seed, "ok", f"{body}, consort={consort}", str(out_dir))


def run_survey(tasks: list[Task]) -> list[Outcome]:
    """Compose+render every genre serially in a single worker process (the FLAC
    render shells out to single-instance REAPER, so genres cannot run concurrently).
    Resilience via the future's exception (L001: no try/except) -- a genre whose
    compose or render raises is recorded as failed and the survey continues. Live
    progress is logged as each genre completes."""
    for var in _BLAS_THREAD_VARS:
        os.environ.setdefault(var, "1")
    outcomes: list[Outcome] = []
    with ProcessPoolExecutor(max_workers=_MAX_WORKERS) as pool:
        pending = [(t, pool.submit(run_genre, t)) for t in tasks]
        for t, future in pending:
            failure: BaseException | None = future.exception()
            if failure is None:
                o: Outcome = future.result()
                _logger.info("OK   %-22s seed %d -> %s (%s)", o.genre, o.seed, o.out_dir, o.detail)
                outcomes.append(o)
                continue
            text: str = str(failure)
            reason: str = (
                text.splitlines()[0] if text else type(failure).__name__)[:_REASON_CHARS]
            _logger.warning("FAIL %-22s seed %d -- %s", t.genre, t.seed, reason)
            outcomes.append(Outcome(t.genre, t.seed, "failed", f"failed: {reason}", t.out_dir))
    return outcomes
