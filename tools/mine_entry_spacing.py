"""Mine a slice's ENTRY SPACING: where the entries fall, how far apart, and at which station.

    python tools/mine_entry_spacing.py --db <canonical.db> --slice <name> [--population exact|all]

Writes `data/mined/<slice>/entry_spacing.yaml`: per movement the entry gaps in bars of its
OWN metre, their histogram, their class against the movement's subject length (pile / link /
stretch), the piles with their journey station, and pooled the per-work envelope W1's
five-seed distribution test is held to. Both confidence populations are ALWAYS written --
`exact` (the corpus's exact head restatements) and `all` (those plus the contour rows) --
because they differ by a factor of several and which one a genre draws from is a RULING, not
a default this tool picks. `--population` records that ruling in the artefact; it changes no
number.

Cores: `analysis.form.entry_population` (which rows are entries), `analysis.form.entry_spacing`
(the gaps and their shape), `analysis.form.journey_stations` (which station a bar sits at),
`analysis.device.detect_seq_runs` (whether an entry sits inside a sequence).

A010: argv is read out here through `analysis.io.tool_args`; no `__main__` guard under
`src/` (check_a010). Both `--db` and `--slice` are REQUIRED (L021). The out path is DERIVED
from `analysis.io.paths.mined_dir`, never taken from argv.
"""
import os
import sqlite3
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.device.detect_devices import body_bars
from analysis.device.detect_seq import SEQ_MIN_BARS
from analysis.device.detect_seq_runs import flat_runs, sequence_runs
from analysis.device.discovery_io import load_decorated
from analysis.form.entry_population import POPULATION_ROLES, bar_of, entries_from_rows
from analysis.form.journey_stations import areas_from_rows, station_at
from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.movement_voices import METRE_REFUSALS, metre_or_refusal
from analysis.io.paths import mined_dir
from analysis.io.tool_args import optional_flag, required_flag
from analysis.form.entry_spacing_report import render
from theory.metre import bar_length

_USAGE: str = ("python tools/mine_entry_spacing.py --db <canonical.db> --slice <name> "
               "[--population exact|all]")
_POPULATIONS: tuple[str, ...] = ("exact", "all")
# "Inside a sequence" is read at the DETECT pass's own floor, not at the measurement floor
# T5 uses. Measured, not chosen: at a two-bar floor the flag SATURATES -- all twelve of BWV
# 772's exact entries sit inside a two-bar run, because two bars of constant root motion is
# a progression and this music is made of those. At three bars the flag discriminates.
_SEQUENCE_FLOOR: int = SEQ_MIN_BARS

_THEME_SQL = ("SELECT off_lo, off_hi, actuator, role, confidence FROM tTheme "
              "WHERE movement = ? ORDER BY off_lo")
_AREA_SQL = "SELECT bar_lo, bar_hi, key FROM tKeyArea WHERE movement = ? ORDER BY bar_lo, bar_hi"


def _subject_lengths(slice_name: str) -> dict[str, tuple[Fraction, str]]:
    """T1's subject length per work with the instrument that measured it.

    The ONSET series first, the corpus's own head-to-answer distance where the onset method
    was silent, and NOTHING where both are (a work with no stated subject length is counted
    out by name, never classed against an invented one). The `head` row's own span is not a
    candidate: it spans five intervals by construction and is never a subject length."""
    path = Path(mined_dir(slice_name)) / "subject_length.yaml"
    assert path.is_file(), (
        f"missing {path}: run tools/mine_subject_length.py --slice {slice_name} first -- a "
        f"gap is classed against the subject's own length, so the two mines are one order")
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    out: dict[str, tuple[Fraction, str]] = {}
    for work, value in (doc.get("theme_entry_whole_notes") or {}).items():
        if not (doc.get("theme_entry_overlaps_head") or {}).get(work, False):
            out[work] = (Fraction(str(value)), "theme")
    for work, value in (doc.get("subjects_whole_notes") or {}).items():
        out[work] = (Fraction(str(value)), "onset")
    return {work: pair for work, pair in out.items() if pair[0] > 0}


def _movement(conn: sqlite3.Connection, *, work: str, movement: int, mined: dict,
              metre: tuple[int, int], runs: tuple[tuple[int, int, int], ...]) -> dict:
    """Everything one movement contributes: its metre, its entries, its subject, its areas."""
    bar: Fraction = bar_length(metre=metre)
    rows = conn.execute(_THEME_SQL, (movement,)).fetchall()
    heads = [(lo, hi) for lo, hi, _a, role, _c in rows if role == "head"]
    assert heads, f"{work}: no tTheme head row, so the corpus states no subject to measure against"
    entries = entries_from_rows(
        rows=[(lo, a, role, c) for lo, _hi, a, role, c in rows if role in POPULATION_ROLES],
        runs=runs, bar_length=bar)
    subject, source = mined[work]
    return {"metre": list(metre), "bar_length": bar, "entries": entries,
            "subject": subject, "subject_source": source,
            "areas": areas_from_rows(rows=conn.execute(_AREA_SQL, (movement,)).fetchall()),
            "merged": sum(1 for _l, _h, _a, role, _c in rows if role in POPULATION_ROLES)
                      - len(entries)}


def mine(*, db: Path, slice_name: str, population: str) -> dict:
    """Read the staged slice and measure every movement's entry spacing."""
    assert db.is_file(), f"corpus DB not found: {db}"
    assert population in _POPULATIONS, (
        f"--population must be one of {_POPULATIONS}, got {population!r}; usage: {_USAGE}")
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    by_work = works_to_movements(slice_movements(conn=conn, db=str(db), slice_name=slice_name))
    stamp = stamp_of(conn, str(db))
    decorated = load_decorated(Path(mined_dir(slice_name)) / "decorated")
    mined = _subject_lengths(slice_name)
    per_work: dict[str, dict] = {}
    refused: list[list[str]] = []
    for work in sorted(by_work, key=work_sort_key):
        movement: int = by_work[work]
        metre = metre_or_refusal(conn, movement)
        if isinstance(metre, str):
            assert metre in METRE_REFUSALS, f"{work}: unknown metre refusal {metre!r}"
            refused.append([work, metre])
            continue
        if work not in mined:
            refused.append([work, "no_subject_length"])
            continue
        piece = decorated[movement]
        runs = flat_runs(sequence_runs(piece, body_bars(piece), min_bars=_SEQUENCE_FLOOR))
        per_work[work] = _movement(conn, work=work, movement=movement, mined=mined,
                                   metre=metre, runs=runs)
    conn.close()
    return {"stamp": stamp, "per_work": per_work, "refused": refused,
            "slice_name": slice_name, "n_works": len(by_work), "population_ruling": population}


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(required_flag(argv, "--db", usage=_USAGE))
    slice_name = required_flag(argv, "--slice", usage=_USAGE)
    population = optional_flag(argv, "--population", default=_POPULATIONS[0], usage=_USAGE)
    result = mine(db=db, slice_name=slice_name, population=population)
    out = os.path.join(mined_dir(slice_name), "entry_spacing.yaml")
    with open(out, "w", encoding="ascii", newline="\n") as handle:
        handle.write(render(result=result, usage=_USAGE))
    print(f"{out}: {len(result['per_work'])} works, {len(result['refused'])} refused")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
