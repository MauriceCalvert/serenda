# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as
# one report; cutting it at a statement count would scatter them away from the report.

"""Measure the section grammar of Bach's manualiter toccatas (docs/Tier3_Design/toccata.md S2).

    .venv\\Scripts\\python.exe tools\\toccata_measure.py profile [BWV ...]
    .venv\\Scripts\\python.exe tools\\toccata_measure.py sections

`profile` prints, per stored movement of BWV 910-916 (default), one character per bar on three rows:
the bar's texture, the number of actuators sounding an onset in it, and the bars where an actuator
ENTERS (after more than two silent bars, or for the first time) or the metre changes. The texture
letters are: S one actuator running (>= 8 onsets, alone), R a running actuator over sparse support,
P two or more actuators busy (>= 4 onsets each), C block chords (>= 60% of onsets struck three or
more at once), h slow (<= 5 onsets, or nothing busy), . silent.

`sections` reads the hand segmentation `SECTIONS` (made from the profile, S2.2) and prints each
section's length, actuator count, the bass of its closing onset as a degree of the movement's tonic,
and, for a FREE or CLOSE section, its running line's stepwise share, leap share and compass.

Reads `corpus/canonical.db` of the MAIN checkout (the DBs live there only, CLAUDE.md), the movement
by `vMovement` (preferred only) and its notes by `vNoteStrict`. Exit code 0 always: a measurement.
"""

import argparse
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

_DB: Path = Path(__file__).resolve().parents[1].parent.parent / "serenda" / "corpus" / "canonical.db"
_WORKS: tuple[str, ...] = ("910", "911", "912", "913", "914", "915", "916")
_DEGREES: tuple[str, ...] = ("1", "b2", "2", "b3", "3", "4", "#4", "5", "b6", "6", "b7", "7")
_LETTER_PC: dict[str, int] = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
_SHARP: str = chr(0x266F)   # the engraved sharp, built from its code point (L019, L026)
_FLAT: str = chr(0x266D)    # the engraved flat
_RUN_ONSETS: int = 8         # a bar line counts as RUNNING at this many onsets
_BUSY_ONSETS: int = 4        # an actuator is BUSY in a bar at this many onsets
_SLOW_ONSETS: int = 5        # a bar this sparse is slow whatever its layout
_CHORD_SIZE: int = 3         # onsets struck together that make a block chord
_CHORD_SHARE: float = 0.6    # share of a bar's onsets in block chords that makes it chordal
_REENTRY_GAP: int = 2        # silent bars after which an actuator's onset is an ENTRY
_STEP_MAX: int = 2           # semitones: a step
_LEAP_MIN: int = 5           # semitones: a leap of a fourth or more
_ROW: int = 50               # bars per printed profile row
_PITCH_CLASSES: int = 12

# The hand segmentation (S2.2): (BWV, movement ordinal, first bar, last bar, kind). 912 is absent --
# its stored movements hold 111 bars of a work several times longer (S2.1) -- and 915/2 duplicates
# 915/1 from bar 22 (the overlap of its two source files, S2.1), so it is skipped.
SECTIONS: tuple[tuple[str, int, int, int, str], ...] = (
    ("910", 1, 1, 18, "FREE"), ("910", 1, 19, 40, "ADAGIO"), ("910", 2, 1, 88, "FUGUE"),
    ("910", 3, 1, 56, "FUGUE"), ("910", 3, 57, 65, "CLOSE"),
    ("911", 1, 1, 4, "FREE"), ("911", 1, 5, 33, "ADAGIO"), ("911", 2, 1, 5, "FREE"),
    ("911", 2, 6, 143, "FUGUE"),
    ("913", 1, 1, 6, "FREE"), ("913", 1, 7, 32, "IMIT"), ("913", 2, 1, 88, "FUGUE"),
    ("913", 3, 1, 25, "ADAGIO"), ("913", 4, 1, 151, "FUGUE"),
    ("914", 1, 1, 5, "FREE"), ("914", 1, 6, 13, "IMIT"), ("914", 2, 1, 28, "IMIT"),
    ("914", 3, 1, 29, "ADAGIO"), ("914", 4, 1, 65, "FUGUE"), ("914", 4, 66, 72, "CLOSE"),
    ("915", 1, 1, 8, "FREE"), ("915", 1, 9, 21, "ADAGIO"), ("915", 1, 22, 71, "FUGUE"),
    ("915", 1, 72, 82, "ADAGIO"), ("915", 3, 1, 111, "FUGUE"), ("915", 3, 112, 115, "CLOSE"),
    ("916", 1, 1, 56, "CONCERTO"), ("916", 2, 1, 24, "ADAGIO"), ("916", 3, 1, 98, "FUGUE"),
)
_LINE_KINDS: frozenset[str] = frozenset({"FREE", "CLOSE"})


def _tonic_pc(key: str) -> int:
    assert key and key[0] in _LETTER_PC, f"movement key {key!r} does not start with a note letter"
    pc: int = _LETTER_PC[key[0]]
    accidental: str = key[1:2]
    pc += 1 if accidental in (_SHARP, "#") else -1 if accidental in (_FLAT, "b") else 0
    return pc % _PITCH_CLASSES


def _texture(bar: list[tuple[int, int, float]]) -> str:
    if not bar:
        return "."
    per_actuator: Counter[int] = Counter(a for a, _p, _o in bar)
    per_onset: Counter[float] = Counter(o for _a, _p, o in bar)
    loads: list[int] = sorted(per_actuator.values(), reverse=True)
    chorded: int = sum(k for k in per_onset.values() if k >= _CHORD_SIZE)
    if len(bar) <= _SLOW_ONSETS:
        return "h"
    if chorded >= _CHORD_SHARE * len(bar):
        return "C"
    if len([k for k in loads if k >= _BUSY_ONSETS]) >= 2:
        return "P"
    if loads[0] >= _RUN_ONSETS:
        return "S" if len(loads) == 1 else "R"
    return "h"


def _movement(db: sqlite3.Connection, bwv: str, ordinal: int) -> tuple[int, str, int, int]:
    row = db.execute("select ID, key, time_num, time_den from vMovement "
                     "where catalog_number = ? and ordinal = ?", (bwv, ordinal)).fetchone()
    assert row is not None, f"BWV {bwv} has no preferred movement {ordinal} in {_DB}"
    return row


def profile(db: sqlite3.Connection, works: list[str]) -> None:
    for bwv in works:
        print(f"===== BWV {bwv}")
        for mid, ordinal, num, den in db.execute(
                "select ID, ordinal, time_num, time_den from vMovement where catalog_number = ? "
                "order by ordinal", (bwv,)).fetchall():
            notes = db.execute("select actuator_ordinal, midiNote, Offset, bar, onset_tick "
                               "from vNoteStrict where movement = ? order by onset_tick", (mid,)).fetchall()
            bars: dict[int, list[tuple[int, int, float]]] = defaultdict(list)
            for a, p, o, b, _t in notes:
                bars[b].append((a, p, o))
            last: int = max(bars)
            marks: list[str] = [" "] * (last + 1)
            seen: dict[int, int] = {}
            for b in range(1, last + 1):
                for a in sorted({x[0] for x in bars[b]}):
                    marks[b] = "E" if a not in seen or b - seen[a] > _REENTRY_GAP else marks[b]
                    seen[a] = b
            for _m, tick, n, d in db.execute("select * from tMovementMetre where movement = ?", (mid,)):
                at: int = next((b for _a, _p, _o, b, t in notes if t >= tick), last)
                marks[at] = "|"
                print(f"  metre -> {n}/{d} at bar {at}")
            tex: str = "".join(_texture(bars.get(b, [])) for b in range(1, last + 1))
            cnt: str = "".join(str(len({x[0] for x in bars.get(b, [])})) for b in range(1, last + 1))
            ent: str = "".join(marks[1:])
            print(f"{bwv}/{ordinal} {num}/{den} bars={last}")
            for i in range(0, last, _ROW):
                print(f"   {i + 1:4d} {tex[i:i + _ROW]}\n        {cnt[i:i + _ROW]}\n        {ent[i:i + _ROW]}")


def sections(db: sqlite3.Connection) -> None:
    for bwv, ordinal, lo, hi, kind in SECTIONS:
        mid, key, _n, _d = _movement(db, bwv, ordinal)
        tonic: int = _tonic_pc(key)
        notes = db.execute("select actuator_ordinal, midiNote, onset_tick from vNoteStrict "
                           "where movement = ? and bar between ? and ? order by onset_tick",
                           (mid, lo, hi)).fetchall()
        assert notes, f"BWV {bwv}/{ordinal} bars {lo}-{hi} hold no notes"
        final: int = notes[-1][2]
        bass: int = min(p for _a, p, t in notes if t == final)
        line: str = (f"{bwv}/{ordinal} b{lo}-{hi} {kind:8s} bars={hi - lo + 1:3d} "
                     f"actuators={len({a for a, _p, _t in notes})} "
                     f"close bass={_DEGREES[(bass - tonic) % _PITCH_CLASSES]}")
        if kind in _LINE_KINDS:
            runner: int = Counter(a for a, _p, _t in notes).most_common(1)[0][0]
            pitches: list[int] = [p for a, p, _t in notes if a == runner]
            moves: list[int] = [abs(y - x) for x, y in zip(pitches, pitches[1:])]
            steps: float = sum(1 for m in moves if 1 <= m <= _STEP_MAX) / len(moves)
            leaps: float = sum(1 for m in moves if m >= _LEAP_MIN) / len(moves)
            line += f"  line: steps={steps:.2f} leaps={leaps:.2f} compass={max(pitches) - min(pitches)}st"
        print(line)


def chords(db: sqlite3.Connection) -> None:
    """Per section: how much of it is struck as CHORDS. A simultaneity is the set of onsets on one
    tick; it is a HAND chord when one actuator strikes two or more of them (a voice is one line, so
    a stacked actuator is a hand, not counterpoint). Printed: the share of onsets inside a hand chord,
    the share of ticks striking at least `_CHORD_SIZE` notes, and the struck-size histogram."""
    for bwv, ordinal, lo, hi, kind in SECTIONS:
        mid, _key, _n, _d = _movement(db, bwv, ordinal)
        notes = db.execute("select actuator_ordinal, onset_tick from vNoteStrict "
                           "where movement = ? and bar between ? and ?", (mid, lo, hi)).fetchall()
        per_tick: dict[int, Counter[int]] = defaultdict(Counter)
        for a, t in notes:
            per_tick[t][a] += 1
        in_hand: int = sum(sum(c.values()) for c in per_tick.values() if max(c.values()) >= 2)
        sizes: Counter[int] = Counter(sum(c.values()) for c in per_tick.values())
        big: float = sum(v for s, v in sizes.items() if s >= _CHORD_SIZE) / len(per_tick)
        hist: str = " ".join(f"{s}:{sizes[s]}" for s in sorted(sizes))
        print(f"{bwv}/{ordinal} b{lo}-{hi} {kind:8s} hand-chord onsets={in_hand / len(notes):.2f} "
              f"ticks>={_CHORD_SIZE}={big:.2f}  sizes {hist}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("report", choices=("profile", "sections", "chords"))
    parser.add_argument("works", nargs="*", default=list(_WORKS))
    args = parser.parse_args()
    assert _DB.is_file(), f"canonical.db not found at {_DB}; the DBs live in the main checkout's corpus/"
    db = sqlite3.connect(f"file:{_DB}?mode=ro", uri=True)
    {"profile": lambda: profile(db, args.works), "sections": lambda: sections(db),
     "chords": lambda: chords(db)}[args.report]()


if __name__ == "__main__":
    main()
