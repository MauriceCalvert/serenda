"""Process-pool executor for the DCP subject sweep (tools/dcp_subject_search.py).

The per-unit task, the parallelism/logging setup, and the streaming pool loop
that rewrites the manifest after every unit completes. Split out of the CLI
facade under M008; the orchestrator (subject_dcp_run) and the thin tool import
these. A008/A009: the imperative shell (process pool, file IO) lives here and
in subject_dcp_run, never in the pure search/certify core.
"""
import logging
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

# The durable manifest is re-ranked and rewritten every this-many completed units, not
# per unit: the accumulated survivor set grows to hundreds of rows, so a per-unit rank +
# whole-file rewrite is quadratic in the unit count. The killed-run record a run keeps
# survives at this granularity; the final rewrite always covers the full set.
_REWRITE_EVERY: int = 25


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


def search_one(
    seed: int, unit: tuple[str, int, tuple[str, ...] | None], *,
    length_bars: int, metre: tuple[int, int], harmonic_rhythm: str,
    per_mode_limit: int = PER_MODE_LIMIT,
) -> _UnitResult:
    """Build the genre-free frame for one sweep unit and run its exhaustive
    search (process-pool task; the brief builds inside the worker). *unit* is
    (mode, opening_degree, skeleton): mode is major|minor, opening_degree is the
    swept opening dimension (1 tonic | 5 dominant), and skeleton pins the harmonic
    skeleton (--skeletons mode) or is None to draw it from the seed. *per_mode_limit*
    is the per-mode sample budget (design S7). (seed/unit are positional: the pool
    feeds them.)"""
    from subject_generator.subject_dcp_brief import build_search_brief
    mode, opening_degree, skeleton = unit
    brief = build_search_brief(
        mode=mode, seed=seed, length_bars=length_bars,
        metre=metre, harmonic_rhythm=harmonic_rhythm,
        opening_degree=opening_degree,
    )
    return search_seed(
        brief=brief, seed=seed,
        harmonic_slots=list(skeleton) if skeleton is not None else None,
        per_mode_limit=per_mode_limit,
    )


def layer_one(
    seed: int, row: dict, *,
    length_bars: int, metre: tuple[int, int], harmonic_rhythm: str,
    distances: tuple[int, int], limit: int,
) -> _UnitResult:
    """Layer CS2 onto one committed S+CS1 survivor and gate the resulting triples (the
    3-voice sinfonia sweep's per-unit task, design S8). *row* is a committed 2-voice
    manifest survivor; the frozen S/CS1 come from its subject_*/cs_* fields and its own
    recorded harmonic_skeleton. Returns (candidate-triple count, admitted survivors) --
    the same _UnitResult shape search_one returns, so run_pool streams it identically.
    (seed/row are positional: the pool feeds them.)"""
    import dataclasses
    from fractions import Fraction
    from counterpoint.solve_layered import FrozenVoice
    from subject_generator.subject_dcp_brief import build_search_brief
    from subject_generator.subject_dcp_bridge import layer_cs2_on_survivor
    from subject_generator.subject_dcp_search import evaluate_pair
    brief = build_search_brief(
        mode=row["home_mode"], seed=seed, length_bars=length_bars,
        metre=metre, harmonic_rhythm=harmonic_rhythm, voice_count=3,
    )
    subject = FrozenVoice(
        degrees=[int(d) for d in row["subject_degrees"]],
        durations=[Fraction(s) for s in row["subject_durations"]],
        pitch_levels=[int(p) for p in row["subject_pitch_levels"]],
        alteration=row.get("subject_alteration"),
    )
    cs1 = FrozenVoice(
        degrees=[int(d) for d in row["cs_degrees"]],
        durations=[Fraction(s) for s in row["cs_durations"]],
        pitch_levels=[int(p) for p in row["cs_pitch_levels"]],
        alteration=row.get("cs_alteration"),
    )
    skeleton: list[str] = [str(x) for x in row["harmonic_skeleton"]]
    pairs = layer_cs2_on_survivor(
        brief=brief, subject=subject, cs1=cs1, skeleton=skeleton,
        distances=distances, seed=seed, limit=limit,
    )
    survivors: list[DcpSubjectResult] = []
    for pair in pairs:
        result = evaluate_pair(pair=pair, brief=brief, seed=seed)
        if result is not None:
            survivors.append(dataclasses.replace(result, skeleton=tuple(skeleton)))
    return len(pairs), survivors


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
    *, future, unit_seed: int,
) -> tuple[int, list[DcpSubjectResult]]:
    """Absorb one completed unit: return (collected-pair count, its survivors). A
    worker crash yields (0, []) -- logged and swallowed via future.exception() (no
    try/except, L001). The caller owns accumulation and the per-unit prize stream."""
    failure: BaseException | None = future.exception()
    if failure is not None:
        _logger.error("unit %d FAILED (%s: %s); continuing",
                      unit_seed, type(failure).__name__, failure)
        return 0, []
    n_collected, results = future.result()
    return n_collected, results


def run_pool(
    *, seeds: list[int],
    unit_args: list[object],
    task: Callable[..., _UnitResult], workers: int, log_file: Path | None,
    rewrite_manifest: Callable[[list[DcpSubjectResult], int], None],
) -> tuple[int, list[DcpSubjectResult]]:
    """Stream units on a process pool: as each completes its survivors are
    absorbed, then the accumulated set re-ranked and
    *rewrite_manifest(ranked, pairs_collected)* called, so output is durable and
    visible during the long run. Per-unit fault isolation via future.exception()
    (L001). A *unit_arg* is opaque to the pool -- the (mode, opening_degree, skeleton)
    tuple of the 2-voice search (search_one), or a committed survivor row of the
    3-voice layered sweep (layer_one); each *task* knows its own unit shape."""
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
        # (invertible, tenth, twelfth, stretto) from the last rewrite -- the meter postfix
        # and the milestone log carry these between rewrites (cosmetic; the final rewrite at
        # done == total always refreshes them).
        last_counts: tuple[int, int, int, int] = (0, 0, 0, 0)
        for done, future in enumerate(as_completed(fut_to_seed), start=1):
            n_collected, unit_results = _absorb_unit(
                future=future, unit_seed=fut_to_seed[future],
            )
            pairs_collected += n_collected
            accumulated.extend(unit_results)
            if done % _REWRITE_EVERY == 0 or done == total:
                ranked: list[DcpSubjectResult] = rank_results(results=accumulated)
                rewrite_manifest(ranked, pairs_collected)
                last_counts = (len(ranked), *capability_counts(ranked))
            inv, tenth, twelfth, stretto = last_counts
            meter.update(
                postfix=f"inv={inv} 10th={tenth} 12th={twelfth} str={stretto}",
            )
            # On a TTY the bar is the meter; detached, log a milestone every ~5% so a
            # watched --log-file still shows progress without one line per unit.
            if not meter.on and (done % milestone == 0 or done == total):
                _logger.info(
                    "progress: %d/%d units done, %d invertible "
                    "(%d @tenth, %d @twelfth, %d stretto)",
                    done, total, inv, tenth, twelfth, stretto,
                )
    meter.close()
    return pairs_collected, rank_results(results=accumulated)
