# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as
# one report; cutting it at a statement count would scatter them away from the report.

"""Per-section facts of Bach's manualiter toccatas (docs/Tier3_Design/toccata.md S2), read off the
decorated corpus.

    .venv\\Scripts\\python.exe tools\\research\\toccata_measure.py

Nothing is re-derived here. The corpus build already writes every layer this reads:
`tCadence` (phase 9, `interpret_cadence`), `tSlice` (phase 8, `decorate_slices`: the notes sounding
at each onset) and `tNoteDeco` (phase 8, `decorate_line`: step iff |interval| <= 2). The texture
per 4-bar window -- notes per bar, treble:bass, `homo` -- is `tools/analysis/form_digest_cli.py`'s,
and the Tier-2 view per movement is `tools/analysis/run_cli.py`'s `payload/tier2/`. The one thing
this file adds is the hand SEGMENTATION `SECTIONS` (toccata.md S2.2): the Tier-2 section layer is a
template (1,210 of 1,230 movements carry the same exordium/body/conclusion), so it cannot cut a
toccata into its sections.

Per section it prints: length; the cadences the corpus states in its last `_CLOSE_BARS` bars; the
share of onset slices sounding at least `_CHORD_MIN` and `_FULL_MIN` notes and the largest; and,
for a FREE or CLOSE section, the step share of its busiest actuator's line (`tNoteDeco`) and its
compass. Reads `corpus/canonical.db` of the MAIN checkout. Exit code 0 always: a measurement.
"""

import argparse
import sqlite3
import sys
from collections import Counter
from pathlib import Path

from main_corpus import CANONICAL_DB

_DB: Path = CANONICAL_DB             # the main checkout's, from any worktree (tools/research/main_corpus.py)
_CLOSE_BARS: int = 2         # a section's close: its last bar and the one before
_CHORD_MIN: int = 3          # a slice sounding this many notes is a chord
_FULL_MIN: int = 4           # ... and this many, a full chord
_LINE_KINDS: frozenset[str] = frozenset({"FREE", "CLOSE"})

# The hand segmentation (S2.2): (BWV, movement ordinal, first bar, last bar, kind). 912 is absent --
# its stored movements hold 111 bars, about half the work (S1). 915 is read against the bwv three-way split
# preferred since the corpus fix of 2026-10-06 (S8): its 3/2 opening is ordinal 1, the fugue and the second
# Adagio ordinal 2, the final fugue and its close ordinal 3.
SECTIONS: tuple[tuple[str, int, int, int, str], ...] = (
    ("910", 1, 1, 18, "FREE"), ("910", 1, 19, 40, "ADAGIO"), ("910", 2, 1, 88, "FUGUE"),
    ("910", 3, 1, 56, "FUGUE"), ("910", 3, 57, 65, "CLOSE"),
    ("911", 1, 1, 4, "FREE"), ("911", 1, 5, 33, "ADAGIO"), ("911", 2, 1, 143, "FUGUE"),
    ("913", 1, 1, 6, "FREE"), ("913", 1, 7, 32, "IMIT"), ("913", 2, 1, 88, "FUGUE"),
    ("913", 3, 1, 25, "ADAGIO"), ("913", 4, 1, 151, "FUGUE"),
    ("914", 1, 1, 5, "FREE"), ("914", 1, 6, 13, "IMIT"), ("914", 2, 1, 28, "IMIT"),
    ("914", 3, 1, 29, "ADAGIO"), ("914", 4, 1, 65, "FUGUE"), ("914", 4, 66, 72, "CLOSE"),
    ("915", 1, 1, 3, "FREE"), ("915", 1, 4, 16, "ADAGIO"), ("915", 2, 1, 50, "FUGUE"),
    ("915", 2, 51, 66, "ADAGIO"), ("915", 3, 1, 111, "FUGUE"), ("915", 3, 112, 115, "CLOSE"),
    ("916", 1, 1, 56, "CONCERTO"), ("916", 2, 1, 24, "ADAGIO"), ("916", 3, 1, 98, "FUGUE"),
)


def _movement(db: sqlite3.Connection, bwv: str, ordinal: int) -> tuple[int, str]:
    row = db.execute("select ID, key from vMovement where catalog_number = ? and ordinal = ?",
                     (bwv, ordinal)).fetchone()
    assert row is not None, f"BWV {bwv} has no preferred movement {ordinal}"
    return row


def _span(db: sqlite3.Connection, mid: int, lo: int, hi: int) -> tuple[float, float]:
    """The section's offset window, whole notes from the movement start (the slices' unit)."""
    first, last = db.execute("select min(Offset), max(Offset) from vNoteStrict "
                             "where movement = ? and bar between ? and ?", (mid, lo, hi)).fetchone()
    assert first is not None, f"movement {mid} bars {lo}-{hi} hold no notes"
    return first, last


def _closes(db: sqlite3.Connection, mid: int, hi: int) -> str:
    rows = db.execute("select bar, type, key, is_final from tCadence where movement = ? "
                      "and bar between ? and ? order by bar", (mid, hi - _CLOSE_BARS + 1, hi)).fetchall()
    return ", ".join(f"b{b} {t} {k}{' FINAL' if f else ''}" for b, t, k, f in rows) or "none stated"


def _chords(db: sqlite3.Connection, mid: int, first: float, last: float) -> str:
    sizes: Counter[int] = Counter(n for (n,) in db.execute(
        "select n_sounding from tSlice where movement = ? and offset between ? and ?", (mid, first, last)))
    total: int = sum(sizes.values())
    assert total, f"movement {mid} has no slices in {first}-{last}; is the decoration layer built?"
    chord: float = sum(v for s, v in sizes.items() if s >= _CHORD_MIN) / total
    full: float = sum(v for s, v in sizes.items() if s >= _FULL_MIN) / total
    return f">={_CHORD_MIN}: {chord:.2f}  >={_FULL_MIN}: {full:.2f}  max {max(sizes)}"


def _line(db: sqlite3.Connection, mid: int, lo: int, hi: int) -> str:
    rows = db.execute("select actuator, midiNote, leap_or_step from vNoteDeco "
                      "where movement = ? and bar between ? and ?", (mid, lo, hi)).fetchall()
    runner: int = Counter(a for a, _p, _s in rows).most_common(1)[0][0]
    line = [(p, s) for a, p, s in rows if a == runner]
    moves: list[str] = [s for _p, s in line if s is not None]
    steps: float = moves.count("step") / len(moves)
    pitches: list[int] = [p for p, _s in line]
    return f"  line: steps={steps:.2f} compass={max(pitches) - min(pitches)}st"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", type=Path, default=_DB, help="canonical.db to read (default: the main checkout's)")
    path: Path = parser.parse_args().db
    assert path.is_file(), f"canonical.db not found at {path}; the DBs live in the main checkout's corpus/"
    db = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    for bwv, ordinal, lo, hi, kind in SECTIONS:
        mid, key = _movement(db, bwv, ordinal)
        first, last = _span(db, mid, lo, hi)
        text: str = (f"{bwv}/{ordinal} b{lo}-{hi} {kind:8s} bars={hi - lo + 1:3d} home={key}\n"
                     f"     close: {_closes(db, mid, hi)}\n     slices {_chords(db, mid, first, last)}")
        print(text + (_line(db, mid, lo, hi) if kind in _LINE_KINDS else ""))


if __name__ == "__main__":
    main()
