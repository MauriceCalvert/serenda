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
reproducible and every genre gets its own seed. A genre that binds no consort of
its own is rendered through ``--consort`` (default harpsichord). Such a genre is
COMPOSED with no consort, so its ``.human.mid`` speaks no dialect: only a consort
whose every voice speaks velocity (the harpsichord, organ, clavichord, recorders)
can render it -- reaper_render's render gate refuses a cc consort (VPO, the cello)
for a voice with no dynamic curve, rightly: it would sound dead-flat. A genre whose
compose or render fails is reported and skipped, never aborting the survey.

Serial by design: the FLAC render shells out to REAPER, which is single-instance,
so genres cannot render concurrently. A run of the full genre set is long (one
REAPER render per piece); ``--no-flac`` skips the audio for a quick score survey.

The survey engine (the queued task, the worker and the pool) lives in
allgenres_survey.py, imported as a flat sibling -- a script's own directory is
sys.path[0], so no path setup is needed.

Usage:
    python tools/allgenres.py                       # -> D:\\Downloads\\allgenres, seed 1000
    python tools/allgenres.py --seed 2000 --bars 32
    python tools/allgenres.py --out some/dir --home-key C
    python tools/allgenres.py --no-flac             # compose + PDF only (skip REAPER)
"""

import argparse
import logging
import sys
from pathlib import Path

from driver_scoring import GENRES_DIR

from allgenres_survey import Outcome, Task, run_survey
from compose_brief_args import _assert_home_key   # single home for the entry-point key guard (#0305)

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
_logger: logging.Logger = logging.getLogger("allgenres")

# A survey tool, not part of the corpus, so it lands outside the repo (operator's
# Downloads) unless --out overrides it.
_DEFAULT_OUT: Path = Path("D:/Downloads/allgenres")
_DEFAULT_SEED: int = 1000     # seeds start here and increment per genre (sorted order)
_DEFAULT_BARS: int = 32
# Rendered through this consort when a genre binds none of its own. Every
# consort-less genre is 2-voice (the standing 2-voice rule), so the 2-voice
# harpsichord maps cleanly -- and speaks velocity, which a piece composed with no
# consort carries; a genre that binds its own consort keeps it.
_DEFAULT_CONSORT: str = "harpsichord"


def _genre_names() -> list[str]:
    """Sorted genre-preset stems (data/genres/*.yaml). Sorted => a reproducible
    seed assignment (genre i gets --seed + i)."""
    return sorted(p.stem for p in GENRES_DIR.glob("*.yaml"))


def _summary(outcomes: list[Outcome], out: Path) -> str:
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
        "--consort", type=str, default=_DEFAULT_CONSORT,
        help=f"consort for the FLAC render when a genre binds none of its own "
             f"(default {_DEFAULT_CONSORT}); it must speak velocity -- a cc consort is "
             f"refused by the render gate, the piece having been composed with no consort",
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
    tasks: list[Task] = [
        Task(
            genre=g, seed=args.seed + i, out_dir=str(args.out / g), bars=args.bars,
            home_key=args.home_key, consort_default=args.consort,
            annotate=args.annotate, flac=args.flac,
        )
        for i, g in selected
    ]
    _logger.info(
        "composing %d genres into %s (%s)",
        len(tasks), args.out, "flac on" if args.flac else "score-only",
    )
    outcomes: list[Outcome] = run_survey(tasks)
    summary: str = _summary(outcomes, args.out)
    (args.out / "allgenres_summary.txt").write_text(summary, encoding="utf-8")
    print(summary, file=sys.stdout)   # deliberate CLI stdout (L016-exempt)
    return sum(1 for o in outcomes if o.status == "failed")


if __name__ == "__main__":
    sys.exit(main())
