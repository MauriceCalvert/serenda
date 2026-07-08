"""Generate one sample per valid Occasion x Form x Idiom combination.

The **legality matrix** (`data/taxonomy/legality.yaml`, genre_taxonomy.md S3/S5)
is the sole source of truth for what is *valid*: an occasion, one of its legal
Forms, and one of that Form's legal Idioms. The genre YAML presets are NOT the
source of truth -- a valid triple may have no backing preset at all (an occasion
placed in the matrix but not yet shipped as a genre). Such a combination is
*valid but unimplemented*: this tool logs a warning for it and moves on, never
crashing the survey.

For every valid triple the tool attempts a compose into
``<out>/<occasion>__<form>__<idiom>/``. A combination that cannot be realised --

  * an occasion with no genre preset (nothing to compose the Form/Idiom over),
  * an idiom legal on the Form but not yet built (e.g. figuration + pedal),
  * a charter-blocked occasion (sinfonia: 3-voice, Forces out of scope),
  * any other compose failure,

-- is reported as a warning with the reason, not a generated piece. The assembly
Form (suite / partita) is routed to the suite composer (a container of movements).

Usage:
    python tools/genresamples.py                       # -> D:\\downloads\\genresamples
    python tools/genresamples.py --out some/dir --seed 7
    python tools/genresamples.py --home-key C          # pin every sample to C
    python tools/genresamples.py --mechanical          # skip the humanised .mid

Determinism: the enumeration is sorted and every triple is composed at one fixed
seed with its Idiom pinned explicitly (no seed-draw), so a run is reproducible.
Exit code is 0 when the survey completes; the unimplemented count is in the
summary (unimplemented cells are expected, not a tool failure).
"""

import argparse
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import NamedTuple

_ROOT: Path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "src"))  # every engine package (brief, driver, ...) lives here

from brief.vector_resolver import Legality, load_legality  # noqa: E402
from common.constants import HUMANISATION_DEFAULT_PROFILE  # noqa: E402
from driver import compose  # noqa: E402
from driver_scoring import GENRES_DIR  # noqa: E402
from theory.harmony_scale import KEY_PC  # noqa: E402  (the accepted key roots)

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
_logger: logging.Logger = logging.getLogger("genresamples")

# The default sample tree. A survey tool, not part of the corpus, so it lands
# outside the repo (operator's Downloads) unless --out overrides it.
_DEFAULT_OUT: Path = Path("D:/downloads/genresamples")

# One fixed seed keeps the survey reproducible; the Idiom is pinned per triple so
# no seed-draw enters (this is a coverage survey, not a variety sweep).
_DEFAULT_SEED: int = 42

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


class _Combo(NamedTuple):
    """One valid point in the taxonomy. ``idiom`` is None only for the assembly
    Form, which is a container and carries no surface idiom of its own."""

    occasion: str
    form: str
    idiom: str | None


class _ComboTask(NamedTuple):
    """A combo queued for compose in a worker process (picklable primitives)."""

    occasion: str
    form: str
    idiom: str | None
    seed: int
    home_key: str | None
    out: Path
    tempo: int | None
    humanise: str | None


class _Outcome(NamedTuple):
    """The survey result for one combo. ``status`` is the falsifiable verdict;
    ``detail`` explains it (a compose summary on success, the reason otherwise)."""

    occasion: str
    form: str
    idiom: str | None
    status: str          # "ok" | "charter_blocked" | "no_preset" | "failed"
    detail: str
    out_path: str | None


def _slug(occasion: str, form: str, idiom: str | None) -> str:
    """The per-combo output subfolder name (filesystem-safe: the vocabulary is all
    lowercase identifiers). Assembly's absent idiom reads as ``none``."""
    return f"{occasion}__{form}__{idiom or 'none'}"


def _valid_combos(legality: Legality) -> list[_Combo]:
    """Every valid (occasion, form, idiom) triple straight from the legality
    matrix -- the ONLY source of truth for validity (never the genre presets).
    Sorted occasions for a deterministic, reproducible survey order."""
    combos: list[_Combo] = []
    for occasion in sorted(legality.occasions):
        for form in legality.legal_forms(occasion):
            idioms: list[str] = legality.legal_idioms(form)
            if not idioms:
                combos.append(_Combo(occasion=occasion, form=form, idiom=None))
                continue
            for idiom in idioms:
                combos.append(_Combo(occasion=occasion, form=form, idiom=idiom))
    return combos


def _run_combo(task: _ComboTask) -> _Outcome:
    """Compose one combo into its own subfolder and return an ``ok`` outcome. Runs
    in a worker process: a combo that cannot be realised RAISES, and the parent
    turns the future's exception into a ``failed`` outcome (L001: the resilience
    lives in the parent, no try/except here). Deterministic per seed."""
    out_dir: Path = task.out / _slug(task.occasion, task.form, task.idiom)

    if task.form == "assembly":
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
        return _Outcome(
            occasion=task.occasion, form=task.form, idiom=task.idiom,
            status="ok", detail=detail, out_path=str(out_dir),
        )

    brief: dict = {"occasion": task.occasion, "form": task.form, "seed": task.seed}
    if task.idiom is not None:
        brief["idiom"] = task.idiom
    if task.home_key is not None:
        brief["home_key"] = task.home_key
    result = compose(
        brief_dict=brief, output_dir=out_dir, tempo_bpm=task.tempo,
        humanise_profile=task.humanise,
    )
    errors = sum(1 for f in result.faults if f.severity == "error")
    warns: int = len(result.faults) - errors
    detail = (
        f"{result.plan.total_bars} bars, {len(result.notes)} notes, "
        f"{errors} err, {warns} warn"
    )
    out_path: str = str(result.note_path) if result.note_path is not None else str(out_dir)
    return _Outcome(
        occasion=task.occasion, form=task.form, idiom=task.idiom,
        status="ok", detail=detail, out_path=out_path,
    )


def _partition(
    *, legality: Legality, combos: list[_Combo], args: argparse.Namespace,
    humanise: str | None,
) -> tuple[list[_Outcome], list[_ComboTask]]:
    """Split the valid combos into the statically-unrealisable (warned without a
    compose attempt) and the attemptable (queued for the pool). A charter-blocked
    occasion and a preset-less occasion are known unrealisable from the matrix +
    filesystem alone, so they need no worker; everything else is attempted and its
    realisability decided by whether the compose succeeds."""
    skipped: list[_Outcome] = []
    tasks: list[_ComboTask] = []
    for c in combos:
        occasion_entry: dict = legality.occasions[c.occasion]
        if bool(occasion_entry.get("charter_blocked", False)):
            skipped.append(_Outcome(
                occasion=c.occasion, form=c.form, idiom=c.idiom,
                status="charter_blocked",
                detail="valid per legality matrix; charter-blocked (out of scope)",
                out_path=None,
            ))
            continue
        preset: str = legality.preset(c.occasion)
        preset_missing: bool = not (GENRES_DIR / f"{preset}.yaml").exists()
        # Assembly does not compose over a <occasion>.yaml preset (the suite
        # composer reads its movement list from the assembly data), so a missing
        # preset never disqualifies it -- only the non-assembly Forms need one.
        if c.form != "assembly" and preset_missing:
            skipped.append(_Outcome(
                occasion=c.occasion, form=c.form, idiom=c.idiom,
                status="no_preset",
                detail=(
                    f"valid per legality matrix; no genre preset "
                    f"(data/genres/{preset}.yaml absent) -- not composable"
                ),
                out_path=None,
            ))
            continue
        tasks.append(_ComboTask(
            occasion=c.occasion, form=c.form, idiom=c.idiom, seed=args.seed,
            home_key=args.home_key, out=args.out, tempo=args.tempo, humanise=humanise,
        ))
    return skipped, tasks


def _run_pool(*, tasks: list[_ComboTask], workers_req: int) -> dict[_Combo, _Outcome]:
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

    outcomes: dict[_Combo, _Outcome] = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        pending = [(t, pool.submit(_run_combo, t)) for t in tasks]
        for t, future in pending:
            key: _Combo = _Combo(occasion=t.occasion, form=t.form, idiom=t.idiom)
            failure: BaseException | None = future.exception()
            if failure is None:
                outcomes[key] = future.result()
                continue
            text: str = str(failure)
            reason: str = (text.splitlines()[0] if text else type(failure).__name__)[:160]
            outcomes[key] = _Outcome(
                occasion=t.occasion, form=t.form, idiom=t.idiom, status="failed",
                detail=f"compose failed: {reason}", out_path=None,
            )
    return outcomes


def _assert_home_key(key: str) -> None:
    """Reject a malformed --home-key up front with a message that names the rule
    (matches tools/compose.py): MAJOR is the bare note (C, Eb, F#), MINOR appends
    'm'; sharps and flats both resolve. Fail once here, not once per combo."""
    root: str = key[:-1] if (key.endswith("m") and len(key) > 1) else key
    assert root in KEY_PC, (
        f"--home-key {key!r} is not a key. MAJOR = the bare note (C, Eb, F#); "
        f"MINOR = append 'm' (Am, Ebm, F#m). Valid roots: {', '.join(sorted(KEY_PC))}"
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Generate one sample per valid Occasion x Form x Idiom combination",
    )
    parser.add_argument(
        "--out", type=Path, default=_DEFAULT_OUT,
        help=f"output tree; one subfolder per combo (default {_DEFAULT_OUT})",
    )
    parser.add_argument(
        "--seed", type=int, default=_DEFAULT_SEED,
        help=f"the fixed compose seed for every combo (default {_DEFAULT_SEED})",
    )
    parser.add_argument(
        "--home-key", "--home", dest="home_key", default=None, metavar="KEY",
        help="pin every sample to this key (MAJOR = bare letter C/Eb/F#, MINOR = "
             "append 'm'). Default: each piece seed-draws from its affect's key set",
    )
    parser.add_argument(
        "--tempo", type=int, default=None,
        help="override playback tempo (BPM); default uses each genre's own tempo",
    )
    parser.add_argument(
        "--workers", type=int, default=0,
        help="parallel compose workers (0 = one per combo, capped at cpu count)",
    )
    parser.add_argument(
        "--humanise", type=str, default=HUMANISATION_DEFAULT_PROFILE,
        metavar="INSTRUMENT/STYLE",
        help=f"humanisation profile for the rendered .mid (default "
             f"{HUMANISATION_DEFAULT_PROFILE}); the .note stays mechanical",
    )
    parser.add_argument(
        "--mechanical", action="store_true",
        help="render a mechanical .mid (disable the default humanisation) -- faster",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="enumerate + classify the combinations and print the survey WITHOUT "
             "composing (the statically-known unimplemented cells only)",
    )
    return parser


def _summary(*, ordered: list[_Outcome], out: Path) -> str:
    """The survey dashboard: a status count roll-up and one row per combo."""
    counts: dict[str, int] = {
        "ok": 0, "attempt": 0, "charter_blocked": 0, "no_preset": 0, "failed": 0,
    }
    for o in ordered:
        counts[o.status] += 1
    unimplemented: int = counts["charter_blocked"] + counts["no_preset"] + counts["failed"]
    lines: list[str] = [
        f"genresamples -> {out}",
        f"valid combinations : {len(ordered)}",
        f"generated          : {counts['ok']}",
    ]
    if counts["attempt"]:  # dry-run only: nothing was composed yet
        lines.append(f"attemptable        : {counts['attempt']}   (dry-run: not yet composed)")
    lines += [
        f"unimplemented      : {unimplemented} "
        f"(no_preset {counts['no_preset']}, unbuilt/failed {counts['failed']}, "
        f"charter-blocked {counts['charter_blocked']})",
        "",
        f"{'status':<16} {'occasion':<12} {'form':<12} {'idiom':<16} detail",
    ]
    for o in ordered:
        lines.append(
            f"{o.status:<16} {o.occasion:<12} {o.form:<12} "
            f"{(o.idiom or '-'):<16} {o.detail}"
        )
    return "\n".join(lines) + "\n"


def main() -> int:
    args = _build_parser().parse_args()
    if args.home_key is not None:
        _assert_home_key(args.home_key)
    humanise: str | None = None if args.mechanical else args.humanise

    legality: Legality = load_legality()
    combos: list[_Combo] = _valid_combos(legality)
    _logger.info("enumerated %d valid combinations from the legality matrix", len(combos))

    skipped, tasks = _partition(
        legality=legality, combos=combos, args=args, humanise=humanise,
    )

    if args.dry_run:
        # Classify only: the statically-known unimplemented cells (charter-blocked,
        # preset-less) are decided; the rest are marked attemptable, uncomposed.
        pool_outcomes = {
            _Combo(occasion=t.occasion, form=t.form, idiom=t.idiom): _Outcome(
                occasion=t.occasion, form=t.form, idiom=t.idiom, status="attempt",
                detail="attemptable (would compose)", out_path=None,
            )
            for t in tasks
        }
    else:
        pool_outcomes = _run_pool(tasks=tasks, workers_req=args.workers)

    by_key: dict[_Combo, _Outcome] = {
        _Combo(occasion=o.occasion, form=o.form, idiom=o.idiom): o for o in skipped
    }
    by_key.update(pool_outcomes)
    ordered: list[_Outcome] = [by_key[c] for c in combos]

    for o in ordered:
        slug: str = _slug(o.occasion, o.form, o.idiom)
        if o.status == "ok":
            _logger.info("OK    %s -> %s (%s)", slug, o.out_path, o.detail)
            continue
        if o.status == "attempt":
            _logger.info("ATTEMPT %s -- %s", slug, o.detail)
            continue
        _logger.warning("UNIMPLEMENTED [%s] %s -- %s", o.status, slug, o.detail)

    args.out.mkdir(parents=True, exist_ok=True)
    summary: str = _summary(ordered=ordered, out=args.out)
    (args.out / "genresamples_summary.txt").write_text(summary, encoding="utf-8")
    print(summary, file=sys.stdout)   # deliberate CLI stdout (L016-exempt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
