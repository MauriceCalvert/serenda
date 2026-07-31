"""The compose side of tools/genresamples.py: one worker per attemptable combo.

Split from genresamples.py (finding #0216, M008) along the seam between deciding
WHICH combinations exist (genresamples_combo.py) and composing them: this module
holds the per-combo worker and the process pool that drives it, including the
memory discipline the fleet needs.

Imported by genresamples.py as a flat sibling: a script's own directory is
sys.path[0], so `import genresamples_pool` needs no path setup. That also puts
this module on the spawned worker's path, which is how `run_combo` unpickles
there. The engine imports below resolve from the checkout's editable install.
"""

import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from driver import compose

from genresamples_combo import ASSEMBLY_FORM, Combo, ComboTask, Outcome, slug

# An assembly (suite / partita) needs a concrete shared home key; when --home-key
# is not given the single pieces seed-draw their key but the container cannot, so
# it falls back to C (matches tools/compose.py's assembly default).
_SUITE_HOME_KEY_DEFAULT: str = "C"

# Each worker process loads the full engine (numpy/OpenBLAS). Across the whole
# valid space there are ~120 composes, so with no cap the pool would size to the
# core count and every worker's BLAS would spin up its own core-sized thread pool
# -- cores^2 thread buffers -> the machine's paging file is exhausted (OpenBLAS
# OOM / WinError 1455) and the pool breaks for ALL futures. A modest process cap
# plus one BLAS thread per worker (below) keeps the fleet's memory flat; the
# composes are not BLAS-bound, so single-threaded BLAS costs nothing.
_DEFAULT_MAX_WORKERS: int = 8
_BLAS_THREAD_VARS: tuple[str, ...] = (
    "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
)

# How much of a failure's first line is worth keeping in the summary row.
_REASON_CHARS: int = 160


def _run_assembly(*, task: ComboTask, out_dir: Path) -> Outcome:
    """Compose the assembly Form through the suite composer (a container of
    movements, not a surface), and roll its movements up into one outcome."""
    from assembly.suite_composer import compose_suite

    home_key: str = task.home_key if task.home_key is not None else _SUITE_HOME_KEY_DEFAULT
    suite = compose_suite(
        occasion=task.occasion, home_key=home_key, seed=task.seed,
        output_dir=out_dir, tempo_bpm=task.tempo, humanise_profile=task.humanise,
    )
    notes: int = sum(len(m.result.notes) for m in suite.movements)
    errors: int = sum(
        sum(1 for f in m.result.faults if f.severity == "error")
        for m in suite.movements
    )
    detail: str = f"suite: {len(suite.movements)} movements, {notes} notes, {errors} err"
    return Outcome(
        occasion=task.occasion, form=task.form, idiom=task.idiom,
        status="ok", detail=detail, out_path=str(out_dir),
    )


def run_combo(task: ComboTask) -> Outcome:
    """Compose one combo into its own subfolder and return an ``ok`` outcome. Runs
    in a worker process: a combo that cannot be realised RAISES, and the parent
    turns the future's exception into a ``failed`` outcome (L001: the resilience
    lives in the parent, no try/except here). Deterministic per seed."""
    out_dir: Path = task.out / slug(task.occasion, task.form, task.idiom)
    if task.form == ASSEMBLY_FORM:
        return _run_assembly(task=task, out_dir=out_dir)

    brief: dict = {"occasion": task.occasion, "form": task.form, "seed": task.seed}
    if task.idiom is not None:
        brief["idiom"] = task.idiom
    if task.home_key is not None:
        brief["home_key"] = task.home_key
    result = compose(
        brief_dict=brief, output_dir=out_dir, tempo_bpm=task.tempo,
        humanise_profile=task.humanise,
    )
    errors: int = sum(1 for f in result.faults if f.severity == "error")
    warns: int = len(result.faults) - errors
    detail: str = (
        f"{result.plan.total_bars} bars, {len(result.notes)} notes, "
        f"{errors} err, {warns} warn"
    )
    out_path: str = str(result.note_path) if result.note_path is not None else str(out_dir)
    return Outcome(
        occasion=task.occasion, form=task.form, idiom=task.idiom,
        status="ok", detail=detail, out_path=out_path,
    )


def run_pool(*, tasks: list[ComboTask], workers_req: int) -> dict[Combo, Outcome]:
    """Compose every attemptable combo in parallel worker processes, keyed by its
    triple. A combo whose compose raises is caught via the future's exception
    (L001: no try/except) and recorded as ``failed`` with the reason -- one dead
    combo never aborts the survey."""
    if not tasks:
        return {}
    cores: int = os.cpu_count() or 1
    # Default parallelism is capped for memory headroom (each worker is a full
    # engine); an explicit --workers overrides. Never more workers than tasks.
    requested: int = workers_req if workers_req > 0 else min(cores, _DEFAULT_MAX_WORKERS)
    workers: int = max(1, min(requested, len(tasks), cores))
    # Pin BLAS to one thread per worker BEFORE the pool spawns, so the (spawned)
    # children inherit it at their numpy import -- this is what stops the cores^2
    # thread-buffer blow-up. setdefault so an operator's own override wins.
    for var in _BLAS_THREAD_VARS:
        os.environ.setdefault(var, "1")
    # Each seed-process fans its countersubject solves out over its own thread
    # pool; divide the cores across the worker processes so they sum to roughly
    # the core count instead of each sizing to the full count (see compose.py).
    os.environ["SERENDA_CS_SOLVE_WORKERS"] = str(max(1, cores // workers))

    outcomes: dict[Combo, Outcome] = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        pending = [(t, pool.submit(run_combo, t)) for t in tasks]
        for t, future in pending:
            key: Combo = Combo(occasion=t.occasion, form=t.form, idiom=t.idiom)
            failure: BaseException | None = future.exception()
            if failure is None:
                outcomes[key] = future.result()
                continue
            text: str = str(failure)
            reason: str = (
                text.splitlines()[0] if text else type(failure).__name__)[:_REASON_CHARS]
            outcomes[key] = Outcome(
                occasion=t.occasion, form=t.form, idiom=t.idiom, status="failed",
                detail=f"compose failed: {reason}", out_path=None,
            )
    return outcomes
