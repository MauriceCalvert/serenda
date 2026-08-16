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

The enumeration and the compose pool live in genresamples_combo.py and
genresamples_pool.py, imported as flat siblings -- a script's own directory is
sys.path[0], so no path setup is needed.
"""

import argparse
import logging
import sys
from pathlib import Path

from brief.legality_matrix import Legality, load_legality
from common.constants import HUMANISATION_DEFAULT_PROFILE
from theory.harmony_scale import KEY_PC  # the accepted key roots

from genresamples_combo import Combo, ComboTask, Outcome, partition, slug, valid_combos
from genresamples_pool import run_pool

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
_logger: logging.Logger = logging.getLogger("genresamples")

# The default sample tree. A survey tool, not part of the corpus, so it lands
# outside the repo (operator's Downloads) unless --out overrides it.
_DEFAULT_OUT: Path = Path("D:/downloads/genresamples")

# One fixed seed keeps the survey reproducible; the Idiom is pinned per triple so
# no seed-draw enters (this is a coverage survey, not a variety sweep).
_DEFAULT_SEED: int = 42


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


def _summary(*, ordered: list[Outcome], out: Path) -> str:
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


def _dry_run_outcomes(tasks: list[ComboTask]) -> dict[Combo, Outcome]:
    """Classify only: the statically-known unimplemented cells (charter-blocked,
    preset-less) are already decided by partition(); everything that WOULD have
    been queued is marked attemptable and left uncomposed."""
    return {
        Combo(occasion=t.occasion, form=t.form, idiom=t.idiom): Outcome(
            occasion=t.occasion, form=t.form, idiom=t.idiom, status="attempt",
            detail="attemptable (would compose)", out_path=None,
        )
        for t in tasks
    }


def _report(ordered: list[Outcome]) -> None:
    """Log one line per combo: OK, ATTEMPT (dry run), or UNIMPLEMENTED."""
    for o in ordered:
        name: str = slug(o.occasion, o.form, o.idiom)
        if o.status == "ok":
            _logger.info("OK    %s -> %s (%s)", name, o.out_path, o.detail)
            continue
        if o.status == "attempt":
            _logger.info("ATTEMPT %s -- %s", name, o.detail)
            continue
        _logger.warning("UNIMPLEMENTED [%s] %s -- %s", o.status, name, o.detail)


def main() -> int:
    args = _build_parser().parse_args()
    if args.home_key is not None:
        _assert_home_key(args.home_key)
    humanise: str | None = None if args.mechanical else args.humanise

    legality: Legality = load_legality()
    combos: list[Combo] = valid_combos(legality)
    _logger.info("enumerated %d valid combinations from the legality matrix", len(combos))

    skipped, tasks = partition(
        legality=legality, combos=combos, args=args, humanise=humanise,
    )
    pool_outcomes: dict[Combo, Outcome] = (
        _dry_run_outcomes(tasks) if args.dry_run
        else run_pool(tasks=tasks, workers_req=args.workers)
    )

    by_key: dict[Combo, Outcome] = {
        Combo(occasion=o.occasion, form=o.form, idiom=o.idiom): o for o in skipped
    }
    by_key.update(pool_outcomes)
    ordered: list[Outcome] = [by_key[c] for c in combos]
    _report(ordered)

    args.out.mkdir(parents=True, exist_ok=True)
    summary: str = _summary(ordered=ordered, out=args.out)
    (args.out / "genresamples_summary.txt").write_text(summary, encoding="utf-8")
    print(summary, file=sys.stdout)   # deliberate CLI stdout (L016-exempt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
