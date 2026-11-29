# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as
# one report; cutting it at a statement count would scatter them away from the report.

"""Where does a toccata fugue's subject end, and its countersubject? Giraud, Groult & Leve (CMMR 2012), on our lines.

    .venv\\Scripts\\python.exe tools\\research\\toccata_subject_ends.py [--fugue 911/2 ...] [--db <canonical.db>]

Their algorithm, adapted to the TOP and BOTTOM lines (toccata_fragments._lines; we have no voices):
  * The first voice sounds alone until the second enters: the first strike where the two lines differ. z is the
    index of the first voice's last strike at or before that onset.
  * Each candidate subject x[0..z+g], g in [-8, +6], is matched against every window of both lines by substitution
    only: an interval scores +1 when its pitch is similar and its inter-onset value equal, 0 when only the value is
    equal, and the window FAILS when a value differs; the first note's value is never checked and the LAST interval
    is scored on pitch alone. Similar = within one semitone (their "pseudo-diatonic" matching, which they report as
    good as true diatonic). A window is an occurrence when it scores at least tau = 0.9 z - 3 (their threshold, z the
    number of the first voice's notes up to the second entry, fixed per fugue: a candidate too short to reach it never
    matches, so short heads cannot win by matching every scale).
  * The subject is the candidate with the most matched intervals summed over its occurrences.
  * The countersubject starts on the strike after the subject; its rough end w is where it has lasted as long as the
    subject; candidates end at w + g, g in [-2, +4], scored the same way, and the countersubject is NOT DETECTED when
    its best candidate has more occurrences than the subject.

Printed per fugue: the entry of the second voice, the scores of every subject candidate, the chosen subject (its
bar.beat span, notes, rhythm, occurrence count), the same for the countersubject, and the hand cut of
docs/Tier3_Design/toccata/toccata_fragments.md S6.2 beside it. Exit code 0 always.
"""
from __future__ import annotations

import argparse
import sqlite3
from fractions import Fraction
from pathlib import Path

from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.corpus_reader import pitch_name
from toccata_fragments import _MOVEMENT_SQL, Entry, _lines, _notes
from toccata_t1_study import _DB
from toccata_variation import _IDEAS

_SUBJECT_G: range = range(-8, 7)
_CS_G: range = range(-2, 5)
_SIMILAR: int = 1        # semitones: two intervals within this are similar


def _second_entry(top: list[Entry], bottom: list[Entry]) -> int:
    """The first onset tick at which the two lines disagree: a second voice sounds."""
    t = {e.tick: e.pitch for e in top}
    b = {e.tick: e.pitch for e in bottom}
    differ: list[int] = [tick for tick in sorted(set(t) | set(b)) if t.get(tick) != b.get(tick)]
    assert differ, "the two outer lines never differ: one voice throughout"
    return differ[0]


def _score(pattern: list[Entry], window: list[Entry]) -> int | None:
    """Matched intervals of *window* against *pattern*, None when a checked value differs."""
    matched: int = 0
    last: int = len(pattern) - 1
    for i in range(1, len(pattern)):
        dp, dq = pattern[i].pitch - pattern[i - 1].pitch, window[i].pitch - window[i - 1].pitch
        if i < last:
            ioi_p = pattern[i + 1].tick - pattern[i].tick
            ioi_w = window[i + 1].tick - window[i].tick
            if ioi_p != ioi_w:
                return None
        matched += int(abs(dp - dq) <= _SIMILAR)
    return matched


def _occurrences(pattern: list[Entry], lines: list[list[Entry]], tau: float) -> list[tuple[int, int, int]]:
    """(line index, start, score) of every window scoring at least tau, overlapping windows thinned to the best."""
    found: list[tuple[int, int, int]] = []
    for li, line in enumerate(lines):
        for s in range(len(line) - len(pattern) + 1):
            sc = _score(pattern, line[s:s + len(pattern)])
            if sc is not None and sc >= tau:
                found.append((li, s, sc))
    kept: list[tuple[int, int, int]] = []
    for occ in sorted(found, key=lambda o: -o[2]):
        if all(o[0] != occ[0] or abs(o[1] - occ[1]) >= len(pattern) for o in kept):
            kept.append(occ)
    return kept


def _best(first: list[Entry], start: int, ends: range, z: int, lines: list[list[Entry]], tau: float):
    """Score every candidate ending at z+g; return [(end index, occurrences, total)] and the best."""
    rows = []
    for g in ends:
        end = z + g
        if end - start < 3 or end >= len(first):
            continue
        occ = _occurrences(first[start:end + 1], lines, tau)
        rows.append((end, occ, sum(o[2] for o in occ)))
    assert rows, "no candidate end inside the first voice"
    return rows, max(rows, key=lambda r: r[2])


def _span(grid: MovementGrid, notes: list[Entry]) -> str:
    a = grid.bar_beat(onset_tick=notes[0].tick)
    b = grid.bar_beat(onset_tick=notes[-1].tick)
    return f"{a[0]}.{float(a[1]):g}-{b[0]}.{float(b[1]):g}"


def _describe(grid: MovementGrid, notes: list[Entry], ppq: int) -> str:
    rhythm = " ".join(str(Fraction(b.tick - a.tick, ppq * 4)) for a, b in zip(notes, notes[1:]))
    return f"{_span(grid, notes)}, {len(notes)} notes: {' '.join(pitch_name(n.pitch) for n in notes)} | {rhythm}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fugue", nargs="*", default=sorted(_IDEAS))
    parser.add_argument("--db", type=Path, default=_DB)
    args = parser.parse_args()
    assert args.db.is_file(), f"canonical.db not found at {args.db}; the DBs live in the main checkout's corpus/"
    db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    print("# Toccata fugues: subject and countersubject ends (Giraud, Groult & Leve 2012, on the outer lines)")
    for key in args.fugue:
        bwv, ordinal = key.split("/")
        _last, ideas = _IDEAS[key]
        movement, _, _, ppq = [r for r in db.execute(_MOVEMENT_SQL, (bwv,)) if r[1] == int(ordinal)][0]
        grid: MovementGrid = movement_grid(db, movement)
        top, bottom = _lines(_notes(db, movement, ppq))
        entry: int = _second_entry(top, bottom)
        # Before the entry the lines coincide; after it the first voice may continue in either line (the answer can
        # enter above or below), so both continuations are tried and the better-scoring subject kept.
        lines = [top, bottom]
        best_rows, best = None, None
        for name, voice in (("top", top), ("bottom", bottom)):
            zz = max(i for i, e in enumerate(voice) if e.tick <= entry)
            rows, pick = _best(voice, 0, _SUBJECT_G, zz, lines, 0.9 * (zz + 1) - 3)
            if best is None or pick[2] > best[2][2]:
                best_rows, best = rows, (name, voice, pick)
        name, voice, (s_end, s_occ, s_total) = best
        e_bar, e_beat = grid.bar_beat(onset_tick=entry)
        print(f"\n## {key}: second voice at {e_bar}.{float(e_beat):g}; first voice continues in the {name} line")
        print("subject candidates (end note, occurrences, matched intervals): " +
              ", ".join(f"{end + 1}:{len(o)}/{t}" for end, o, t in best_rows))
        subject = voice[:s_end + 1]
        print(f"- SUBJECT {_describe(grid, subject, ppq)}; {len(s_occ)} occurrences")
        cs_start = s_end + 1
        length = subject[-1].tick - subject[0].tick
        w = max(i for i, e in enumerate(voice) if e.tick - voice[cs_start].tick <= length)
        rows, (c_end, c_occ, _t) = _best(voice, cs_start, _CS_G, w, lines, 0.9 * (w - cs_start + 1) - 3)  # lawcheck: L028 tau is a COUNT of intervals, from the count of notes
        if len(c_occ) > len(s_occ):
            print(f"- COUNTERSUBJECT not detected (best candidate {len(c_occ)} occurrences > the subject's)")
        else:
            print(f"- COUNTERSUBJECT {_describe(grid, voice[cs_start:c_end + 1], ppq)}; {len(c_occ)} occurrences")
        hand = {letter: f"{start}-{end}" for letter, _side, start, end in ideas}
        print("- hand cuts (toccata_fragments.md S6.2): " + ", ".join(f"{k} {v}" for k, v in hand.items()))


if __name__ == "__main__":
    main()
