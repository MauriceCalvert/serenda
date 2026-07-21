"""Compose one piece of every genre preset and render its full audition bundle.

For each genre in ``data/genres/`` (one ``.yaml`` preset == one genre) this composes
a ~32-bar piece and delivers exactly five artifacts into ``<out>/<genre>/``:

    <stem>.flac   the Werckmeister-III / A4=415 audio render (REAPER + Sforzando)
    <stem>.mid    the mechanical SCORE MIDI
    <stem>.pdf    the engraved LilyPond score (clean urtext; --annotate for marks)
    <stem>.note   the engraved text score
    <stem>.trace  the run trace

(``stem`` == ``<genre>_<key>_<seed>``.) The humanised ``.mid`` plus the ``.ly`` /
``.mxl`` engraving intermediates are pruned once the FLAC is rendered, so the
folder holds only the five deliverables.

Seeds START at ``--seed N`` and increment per genre in sorted order, so the run is
reproducible and every genre gets its own seed. A genre that binds no ensemble of
its own is rendered through ``--ensemble`` (default harpsichord). A genre whose
compose or render fails is reported and skipped, never aborting the survey.

Serial by design: the FLAC render shells out to REAPER, which is single-instance,
so genres cannot render concurrently. A run of the full genre set is long (one
REAPER render per piece); ``--no-flac`` skips the audio for a quick score survey.

Usage:
    python tools/allgenres.py                       # -> D:\\Downloads\\allgenres, seed 1000
    python tools/allgenres.py --seed 2000 --bars 32
    python tools/allgenres.py --out some/dir --home-key C
    python tools/allgenres.py --no-flac             # compose + PDF only (skip REAPER)
"""

import argparse
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import NamedTuple

_ROOT: Path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "src"))    # the engine packages (brief, driver, ...)
sys.path.insert(0, str(_ROOT))            # so `import publisher` (the FLAC render edge) resolves

from common.constants import HUMANISATION_DEFAULT_PROFILE  # noqa: E402
from driver import compose  # noqa: E402
from driver_scoring import GENRES_DIR  # noqa: E402
from theory.harmony_scale import KEY_PC  # noqa: E402  (the accepted key roots)
from publisher.render import render_flac  # noqa: E402

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
_logger: logging.Logger = logging.getLogger("allgenres")

# A survey tool, not part of the corpus, so it lands outside the repo (operator's
# Downloads) unless --out overrides it.
_DEFAULT_OUT: Path = Path("D:/Downloads/allgenres")
_DEFAULT_SEED: int = 1000     # seeds start here and increment per genre (sorted order)
_DEFAULT_BARS: int = 32
# Rendered through this ensemble when a genre binds none of its own. Every
# ensemble-less genre is 2-voice (the standing 2-voice rule), so the 2-voice
# harpsichord maps cleanly; a genre that binds its own ensemble keeps it.
_DEFAULT_ENSEMBLE: str = "harpsichord"

# Cap BLAS to one thread per process before the pool spawns (numpy/OpenBLAS would
# otherwise size a core-count thread pool and exhaust the paging file, WinError
# 1455). setdefault so an operator's own override wins. Matches genresamples.py.
_BLAS_THREAD_VARS: tuple[str, ...] = (
    "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
)

# Intermediates pruned once the .flac is rendered, so the delivered folder holds
# only the five artifacts (.flac/.mid/.pdf/.note/.trace): the humanised MIDI and
# the .ly/.mxl engraving sources, plus the .rpp REAPER project the FLAC render
# clones next to its output.
_PRUNE_SUFFIXES: tuple[str, ...] = (".human.mid", ".ly", ".mxl", ".rpp")


class _Task(NamedTuple):
    """One genre queued for compose+render in the worker (picklable primitives)."""

    genre: str
    seed: int
    out_dir: str
    bars: int
    home_key: str | None
    ensemble_default: str
    annotate: bool
    flac: bool


class _Outcome(NamedTuple):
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


def _run_genre(task: _Task) -> _Outcome:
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
    errors: int = sum(1 for f in result.faults if f.severity == "error")
    pdf: str = "ok" if result.pdf_path is not None else "MISSING"
    body: str = (
        f"{result.plan.total_bars} bars, {len(result.notes)} notes, "
        f"{errors} err, pdf={pdf}"
    )
    if not task.flac:
        _prune_intermediates(result.note_path)
        return _Outcome(task.genre, task.seed, "no_flac", f"{body} (flac skipped)", str(out_dir))

    ensemble: str = result.brief.ensemble or task.ensemble_default
    render_flac(
        human_mid=result.human_mid_path,
        out_flac=result.note_path.with_suffix(".flac"),
        ensemble=ensemble,
    )
    _prune_intermediates(result.note_path)
    return _Outcome(task.genre, task.seed, "ok", f"{body}, ensemble={ensemble}", str(out_dir))


def _genre_names() -> list[str]:
    """Sorted genre-preset stems (data/genres/*.yaml). Sorted => a reproducible
    seed assignment (genre i gets --seed + i)."""
    return sorted(p.stem for p in GENRES_DIR.glob("*.yaml"))


def _run_survey(tasks: list[_Task]) -> list[_Outcome]:
    """Compose+render every genre serially in a single worker process (the FLAC
    render shells out to single-instance REAPER, so genres cannot run concurrently).
    Resilience via the future's exception (L001: no try/except) -- a genre whose
    compose or render raises is recorded as failed and the survey continues. Live
    progress is logged as each genre completes."""
    for var in _BLAS_THREAD_VARS:
        os.environ.setdefault(var, "1")
    os.environ["SERENDA_CS_SOLVE_WORKERS"] = "1"
    outcomes: list[_Outcome] = []
    with ProcessPoolExecutor(max_workers=1) as pool:
        pending = [(t, pool.submit(_run_genre, t)) for t in tasks]
        for t, future in pending:
            failure: BaseException | None = future.exception()
            if failure is None:
                o: _Outcome = future.result()
                _logger.info("OK   %-22s seed %d -> %s (%s)", o.genre, o.seed, o.out_dir, o.detail)
                outcomes.append(o)
                continue
            text: str = str(failure)
            reason: str = (text.splitlines()[0] if text else type(failure).__name__)[:180]
            _logger.warning("FAIL %-22s seed %d -- %s", t.genre, t.seed, reason)
            outcomes.append(_Outcome(t.genre, t.seed, "failed", f"failed: {reason}", t.out_dir))
    return outcomes


def _assert_home_key(key: str) -> None:
    """Reject a malformed --home-key up front (matches tools/compose.py): MAJOR is
    the bare note (C, Eb, F#), MINOR appends 'm'; sharps and flats both resolve."""
    root: str = key[:-1] if (key.endswith("m") and len(key) > 1) else key
    assert root in KEY_PC, (
        f"--home-key {key!r} is not a key. MAJOR = the bare note (C, Eb, F#); "
        f"MINOR = append 'm' (Am, Ebm, F#m). Valid roots: {', '.join(sorted(KEY_PC))}"
    )


def _summary(outcomes: list[_Outcome], out: Path) -> str:
    """The survey dashboard: a status roll-up and one row per genre."""
    counts: dict[str, int] = {"ok": 0, "no_flac": 0, "failed": 0}
    for o in outcomes:
        counts[o.status] += 1
    lines: list[str] = [
        f"allgenres -> {out}",
        f"genres          : {len(outcomes)}",
        f"rendered (flac) : {counts['ok']}",
        f"score-only      : {counts['no_flac']}",
        f"failed          : {counts['failed']}",
        "",
        f"{'status':<8} {'genre':<22} {'seed':<6} detail",
    ]
    for o in sorted(outcomes, key=lambda x: x.genre):
        lines.append(f"{o.status:<8} {o.genre:<22} {o.seed:<6} {o.detail}")
    return "\n".join(lines) + "\n"


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Compose one piece of every genre + render the audition bundle",
    )
    parser.add_argument(
        "--out", type=Path, default=_DEFAULT_OUT,
        help=f"output root; one subfolder per genre (default {_DEFAULT_OUT})",
    )
    parser.add_argument(
        "--seed", type=int, default=_DEFAULT_SEED,
        help=f"first seed; genre i (sorted) gets --seed + i (default {_DEFAULT_SEED})",
    )
    parser.add_argument(
        "--bars", "--total-bars", dest="bars", type=int, default=_DEFAULT_BARS,
        help=f"bars per piece (default {_DEFAULT_BARS}); a self-sizing genre ignores it",
    )
    parser.add_argument(
        "--ensemble", type=str, default=_DEFAULT_ENSEMBLE,
        help=f"ensemble for the FLAC render when a genre binds none of its own "
             f"(default {_DEFAULT_ENSEMBLE})",
    )
    parser.add_argument(
        "--home-key", "--home", dest="home_key", default=None, metavar="KEY",
        help="pin every piece to this key (MAJOR = bare letter C/Eb/F#, MINOR = "
             "append 'm'). Default: each genre seed-draws from its affect's key set",
    )
    parser.add_argument(
        "--annotate", action="store_true",
        help="engrave a SELF-DESCRIBING PDF (analysis marks); default is clean urtext",
    )
    parser.add_argument(
        "--no-flac", dest="flac", action="store_false",
        help="compose + engrave the PDF only; skip the REAPER FLAC render",
    )
    parser.add_argument(
        "--only", type=str, default=None, metavar="G1,G2",
        help="compose only these comma-separated genres (default: every preset). "
             "Seeds still follow the full sorted order, so a genre's seed is the "
             "same whether or not it is selected",
    )
    return parser


def _select(genres: list[str], only: str | None) -> list[tuple[int, str]]:
    """The (index, genre) pairs to compose. ``index`` is the position in the FULL
    sorted list (so seed == --seed + index is stable under --only); ``only`` (a
    comma list) filters to a subset, rejecting any unknown name up front."""
    if only is None:
        return list(enumerate(genres))
    wanted: set[str] = {g.strip() for g in only.split(",") if g.strip()}
    unknown: set[str] = wanted - set(genres)
    assert not unknown, (
        f"--only names unknown genres: {sorted(unknown)}; the presets are {genres}"
    )
    return [(i, g) for i, g in enumerate(genres) if g in wanted]


def main() -> int:
    args = _build_parser().parse_args()
    if args.home_key is not None:
        _assert_home_key(args.home_key)
    genres: list[str] = _genre_names()
    selected: list[tuple[int, str]] = _select(genres, args.only)
    args.out.mkdir(parents=True, exist_ok=True)
    tasks: list[_Task] = [
        _Task(
            genre=g, seed=args.seed + i, out_dir=str(args.out / g), bars=args.bars,
            home_key=args.home_key, ensemble_default=args.ensemble,
            annotate=args.annotate, flac=args.flac,
        )
        for i, g in selected
    ]
    _logger.info(
        "composing %d genres into %s (%s)",
        len(tasks), args.out, "flac on" if args.flac else "score-only",
    )
    outcomes: list[_Outcome] = _run_survey(tasks)
    summary: str = _summary(outcomes, args.out)
    (args.out / "allgenres_summary.txt").write_text(summary, encoding="utf-8")
    print(summary, file=sys.stdout)   # deliberate CLI stdout (L016-exempt)
    return sum(1 for o in outcomes if o.status == "failed")


if __name__ == "__main__":
    sys.exit(main())
