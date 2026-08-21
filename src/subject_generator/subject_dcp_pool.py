"""Process-pool executor for the DCP subject sweep (tools/dcp_subject_search.py).

The per-unit task, the parallelism/logging setup, and the streaming pool loop
that rewrites the manifest after every unit completes. Split out of the CLI
facade under M008; the orchestrator (subject_dcp_run) and the thin tool import
these. A008/A009: the imperative shell (process pool, file IO) lives here and
in subject_dcp_run, never in the pure search/certify core.
"""
import logging
import os
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from subject_generator.subject_dcp_progress import ProgressMeter
from subject_generator.subject_dcp_report import write_dcp_manifest
from subject_generator.subject_dcp_bridge import PER_MODE_LIMIT
from subject_generator.subject_dcp_result_rank import rank_results
from subject_generator.subject_dcp_search import (
    DcpSubjectResult,
    search_seed,
)

_logger: logging.Logger = logging.getLogger("dcp_subject_search")
_LOG_FORMAT: str = "%(asctime)s %(levelname)s %(name)s: %(message)s"

# Per-candidate pipeline loggers quieted to WARNING during a sweep. keep_all
# walks the FULL head pool, so each unit runs hundreds of statement-gate
# check_piece calls and cell-table builds; their INFO diagnostics (out-of-
# compass range notes, parallel rejections, cell dumps, per-candidate "passed
# all gates") would flood the watched log thousands of lines deep -- a 3-unit
# confirm run logged 24,704 range lines alone. None are sweep progress and all
# are still acted on as return values; the sweep's own INFO lines (head-pool
# size, the Phase-3 heartbeat, DCP survivors, the per-unit funnel and overall
# progress) stay. WARNING/ERROR from these loggers still surface.
_QUIET_LOGGERS: tuple[str, ...] = (
    "checker.piece_checker",
    "subject_generator.cells_extract",
    "subject_generator.cell_tables_pair_tables",
    "subject_generator.generate",
)

_UnitResult = tuple[int, list[DcpSubjectResult]]


def configure_logging(*, log_file: Path | None) -> None:
    """Console INFO logging, optionally mirrored to *log_file* so a detached
    sweep can be watched live (Get-Content -Wait / tail -f). Quiets the noisy
    per-candidate pipeline loggers to WARNING (runs in every worker via the
    pool initializer, where the noise is generated)."""
    logging.basicConfig(level=logging.INFO, format=_LOG_FORMAT)
    for name in _QUIET_LOGGERS:
        logging.getLogger(name).setLevel(logging.WARNING)
    if log_file is None:
        return
    log_file.parent.mkdir(parents=True, exist_ok=True)
    handler: logging.FileHandler = logging.FileHandler(log_file, encoding="utf-8")
    handler.setFormatter(logging.Formatter(_LOG_FORMAT))
    logging.getLogger().addHandler(handler)


def _worker_log_init(log_file: Path | None) -> None:
    """Process-pool initializer: mirror the parent's logging config so worker
    progress lines reach the console and the --log-file too. (Positional
    parameter: ProcessPoolExecutor initargs is positional by mechanism.)"""
    configure_logging(log_file=log_file)


def set_solve_parallelism(*, workers: int) -> None:
    """Divide the cores across the worker processes so each worker's CP-SAT
    thread pool (solve_pool.solve_workers) sizes to cores/workers, not the full
    core count -- the fix for the 384-thread oversubscription that OOM'd the
    first sweep. Set in the PARENT before the pool spawns; the child reads it when
    it BUILDS its pool, at its first solve (#0233), so the write no longer has to
    beat an import to be seen (mirrors compose_run/genresamples)."""
    cores: int = os.cpu_count() or 1
    os.environ["SERENDA_CS_SOLVE_WORKERS"] = str(max(1, cores // max(1, workers)))


def search_one(
    seed: int, unit: tuple[str, tuple[str, ...] | None], *,
    length_bars: int, metre: tuple[int, int], harmonic_rhythm: str,
    per_mode_limit: int = PER_MODE_LIMIT,
) -> _UnitResult:
    """Build the genre-free frame for one sweep unit and run its exhaustive
    search (process-pool task; the brief builds inside the worker). *unit* is
    (mode, skeleton): mode is major|minor, and skeleton pins the harmonic
    skeleton (--skeletons mode) or is None to draw it from the seed.
    *per_mode_limit* is the per-mode sample budget (design S7). (seed/unit are
    positional: the pool feeds them.)"""
    from subject_generator.subject_dcp_brief import build_search_brief
    mode, skeleton = unit
    brief = build_search_brief(
        mode=mode, seed=seed, length_bars=length_bars,
        metre=metre, harmonic_rhythm=harmonic_rhythm,
    )
    return search_seed(
        brief=brief, seed=seed,
        harmonic_slots=list(skeleton) if skeleton is not None else None,
        per_mode_limit=per_mode_limit,
    )


def enumerate_sweep_skeletons(
    *, mode: str, length_bars: int, metre: tuple[int, int],
    harmonic_rhythm: str,
) -> list[tuple[str, ...]]:
    """Every harmonic skeleton the frame can draw for *mode* -- the --skeletons
    axis. Enumerated per mode: major and minor walk different progression
    graphs, so a "both" sweep enumerates each."""
    from subject_generator.subject_dcp_brief import build_search_brief
    from subject_generator.subject_dcp_harmony import enumerate_harmonic_skeletons
    brief = build_search_brief(
        mode=mode, seed=0, length_bars=length_bars,
        metre=metre, harmonic_rhythm=harmonic_rhythm,
    )
    return enumerate_harmonic_skeletons(
        brief=brief, length_bars=brief.subject_length_bars,
    )


def capability_counts(results: list[DcpSubjectResult]) -> tuple[int, int, int]:
    """(tenth-capable, twelfth-capable, stretto-bearing) over *results*."""
    tenth: int = sum(1 for r in results if 9 in r.certification.certified_distances)
    twelfth: int = sum(1 for r in results if 11 in r.certification.certified_distances)
    stretto: int = sum(1 for r in results if r.stretto_offsets)
    return tenth, twelfth, stretto


def _absorb_unit(
    *, future, unit_seed: int, accumulated: list[DcpSubjectResult],
) -> int:
    """Absorb one completed unit into *accumulated*; return its collected-pair
    count (0 on a worker crash, logged and swallowed via future.exception() --
    no try/except, L001)."""
    failure: BaseException | None = future.exception()
    if failure is not None:
        _logger.error("unit %d FAILED (%s: %s); continuing",
                      unit_seed, type(failure).__name__, failure)
        return 0
    n_collected, results = future.result()
    accumulated.extend(results)
    return n_collected


def run_pool(
    *, seeds: list[int],
    unit_args: list[tuple[str, tuple[str, ...] | None]],
    task: Callable[..., _UnitResult], workers: int, log_file: Path | None,
    rewrite_manifest: Callable[[list[DcpSubjectResult], int], None],
) -> tuple[int, list[DcpSubjectResult]]:
    """Stream units on a process pool: as each completes its survivors are
    absorbed, re-ranked, and *rewrite_manifest(ranked, pairs_collected)* is
    called, so output is durable and visible during the long run. Per-unit
    fault isolation via future.exception() (L001)."""
    accumulated: list[DcpSubjectResult] = []
    pairs_collected: int = 0
    total: int = len(seeds)
    meter: ProgressMeter = ProgressMeter(total=total, desc="DCP sweep")
    milestone: int = max(1, total // 20)   # ~5% steps for the detached --log-file view
    # RECYCLE each worker after every unit (max_tasks_per_child=1): keep_all
    # gives each unit a heavy footprint (hundreds of pairs + cell tables) that
    # Python does not return to the OS, so a PERSISTENT worker's RSS climbs unit
    # after unit until 8 workers at their high-water mark exhaust RAM (the
    # MemoryError + BrokenProcessPool cascade that halved a full sweep ~unit 33).
    # A fresh process per unit resets RSS to baseline, so peak = workers x one
    # unit, which fits. Requires Python 3.11+.
    with ProcessPoolExecutor(
        max_workers=max(1, workers),
        initializer=_worker_log_init, initargs=(log_file,),
        max_tasks_per_child=1,
    ) as pool:
        fut_to_seed: dict = {
            pool.submit(task, s, ua): s for s, ua in zip(seeds, unit_args)
        }
        for done, future in enumerate(as_completed(fut_to_seed), start=1):
            pairs_collected += _absorb_unit(
                future=future, unit_seed=fut_to_seed[future],
                accumulated=accumulated,
            )
            ranked: list[DcpSubjectResult] = rank_results(results=accumulated)
            rewrite_manifest(ranked, pairs_collected)
            tenth, twelfth, stretto = capability_counts(ranked)
            meter.update(
                postfix=f"inv={len(ranked)} 10th={tenth} 12th={twelfth} str={stretto}",
            )
            # On a TTY the bar is the meter; detached, log a milestone every ~5% so a
            # watched --log-file still shows progress without one line per unit.
            if not meter.on and (done % milestone == 0 or done == total):
                _logger.info(
                    "progress: %d/%d units done, %d invertible "
                    "(%d @tenth, %d @twelfth, %d stretto)",
                    done, total, len(ranked), tenth, twelfth, stretto,
                )
    meter.close()
    return pairs_collected, rank_results(results=accumulated)
