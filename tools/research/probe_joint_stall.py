"""Measure the JOINT STALL of Bach's subject/countersubject pairs (#0498).

    python tools/research/probe_joint_stall.py [--db corpus/canonical.db]

Blind Bob's sentence is the spec: *the companion line stalls in the same half-bar*, so an entry's
second half has two pitches in each voice and no motion in either. `counterpoint.cs_build_rhythm`
already draws the countersubject's ATTACK COUNT per beat from Bach's own conditional table, but an
attack is not motion -- a restruck or held pitch attacks and stands still -- so the table cannot
see the property Bob names. This measures it directly, over the same population the figure mine
uses (`analysis.device.extract_countersubject`: voice A's line against the first answer).

A voice sounds N PITCHES over a span: the one held into it plus every distinct pitch attacked
inside it. It is STILL when that is one -- holding, resting, or restriking a single pitch -- and a
two-note alternation sounds two however often it repeats, which is the figure Bob named. The
measurement is the conditional his sentence asks for: given the SUBJECT (the answer, voice B)
sounds one pitch over a span, how many does the companion sound? Reported at the crotchet beat
(the grain the construction draws on) and at the half bar (the grain Bob names), with the negative
result written out either way, and split by metre because the construction builds x/4 only. The
looser condition the rule could have taken -- the subject merely SLOWING rather than standing still
-- is reported beside it, because it is what picks the condition.
"""
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

from analysis.device.countersubject_types import CsLine, CsWindow
from analysis.device.extract_countersubject import extract_windows
from analysis.device.extract_countersubject_io import read_movements

_DEFAULT_DB: str = "corpus/canonical.db"
# The beat denominator the constructed countersubject is built on (cs_build_rhythm).
_CROTCHET: int = 4
# The half bar Bob names, as a fraction of the bar.
_HALF: Fraction = Fraction(1, 2)
# A voice is STILL over a span when it sounds this many pitches; the obligation the rule states.
_STILL: int = 1
_OBLIGATION: int = 3
# The looser condition the rule could have taken: the subject merely SLOWING, not standing still.
_SLOWING: int = 2


def _pitches(line: CsLine, lo: Fraction, hi: Fraction) -> int:
    """How many DISTINCT pitches *line* sounds across [lo, hi): the one held into the span plus
    every pitch attacked inside it. The measure `counterpoint.cs_build_motion` enforces."""
    before = line.sounding(lo)
    heard: set[int] = set() if before is None else {before.midi}
    return len(heard | {note.midi for note in line.between(lo, hi)})


def _spans(window: CsWindow, length: Fraction) -> list[Fraction]:
    """Starts of the spans of *length* lying wholly inside *window*, aligned on the bar line."""
    first: Fraction = (window.tb // length + (1 if window.tb % length else 0)) * length
    return [first + i * length for i in range((window.t1 - first) // length)]


def _census(windows: tuple[CsWindow, ...], length_of, subject_at_most: int = _STILL) -> tuple[int, int, int, int]:
    """(spans, spans the subject SOUNDS at most *subject_at_most* pitches through, of those the
    spans the companion is also still through, the spans it sounds the obligation's three+).

    At least one: a span the subject RESTS through is not a span it stands still through -- there is
    no vertical there at all -- and admitting it moves the crotchet census by 2 spans."""
    total = still = joint = moving = 0
    for window in windows:
        length: Fraction = length_of(window)
        for start in _spans(window, length):
            total += 1
            heard_subject: int = _pitches(window.ans_line, start, start + length)
            if not _STILL <= heard_subject <= subject_at_most:
                continue
            still += 1
            heard: int = _pitches(window.cs_line, start, start + length)
            joint += 1 if heard <= _STILL else 0
            moving += 1 if heard >= _OBLIGATION else 0
    return total, still, joint, moving


def _report(name: str, counts: tuple[int, int, int, int], subject_at_most: int = _STILL) -> None:
    total, still, joint, moving = counts
    print(f"  {name}: {total} spans; subject sounds at most {subject_at_most} pitch(es) in {still}; "
          f"companion also one in {joint}/{still}; companion three or more in {moving}/{still}")


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
    assert db.is_file(), (
        f"corpus DB not found: {db}. The canonical corpus is gitignored and lives in the main "
        f"checkout only (CLAUDE.md); run this probe with --db pointing at it.")
    conn = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    census = extract_windows(read_movements(conn))
    conn.close()
    x4: tuple[CsWindow, ...] = tuple(w for w in census.windows if w.metre[1] == _CROTCHET)
    print(f"{len(census.windows)} countersubject windows of {census.movements} movements; "
          f"{len(x4)} in x/4, the metres the constructed line is built for")
    for label, pool in (("ALL metres", census.windows), ("x/4 only", x4)):
        print(f" {label}:")
        _report("crotchet beat", _census(pool, lambda w: w.beat))
        _report("half bar", _census(pool, lambda w: w.bar * _HALF))
        _report("bar", _census(pool, lambda w: w.bar))
        _report("half bar, subject merely SLOWING",
                _census(pool, lambda w: w.bar * _HALF, _SLOWING), _SLOWING)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
