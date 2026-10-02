# lawcheck: M008 analysis tool -- M3c.3 (a): Bach's cross-voice raised/natural 6-7 pairs within a beat, by shape
"""measure_cross_relation_shapes -- how Bach sounds a raised 6th or 7th against its natural in another voice.

M3c.3 (output/nvoice_parts/m3/m3c3/STOP.md S2-S3; ruled 2026-10-02: "the sweep certifies the stored spelling
against R014 cross relations"). Bob refused one shape in a minor duetto: the bass's raised leading note held while
the upper voice sounds its natural a beat later, the raised note never resolving up. This tool counts, over the
two-voice minor slices (`inventions`, `duetti`, canonical.db through `vNoteStrict` and `tHarmony`), every pair of
notes in DIFFERENT voices where one is the raised 6th or 7th of the local MINOR key (`tHarmony.local_key` at its
onset) and the other the same letter natural, the two onsets at most one metric beat apart. Each pair is classified:
- `simultaneous`: the two notes sound together (the library already refuses these, #0463);
- else by the RAISED note's own next note: `up` (rises a semitone or tone -- the raised note resolves as a raised
  6/7 does), `held` (the voice's next onset is more than a beat away), `other` (falls, repeats, or leaps).
Reported per movement and in total, with the raised note's degree (6 or 7) and which comes first.

    .venv\\Scripts\\python.exe tools\\measure_cross_relation_shapes.py [path\\to\\canonical.db]
"""
from __future__ import annotations

import bisect
import sqlite3
import sys
from collections import Counter
from pathlib import Path

from analysis.io.mined_slice import slice_movements
from corpus.tools.canonical.decorate_music import name_to_pc

DEFAULT_DB = Path("D:/projects/serenda/corpus/canonical.db")
SLICES = ("inventions", "duetti")
RAISED = {9: 6, 11: 7}       # semitones above the minor tonic -> the degree it raises
NATURAL = {8: 6, 10: 7}
STEP_UP = (1, 2)
COMPOUND_GROUP = 3

_NOTES = """SELECT rawOffset, Duration, midiNote, actuator_ordinal FROM vNoteStrict
            WHERE movement = ? AND junk_reason IS NULL AND Duration IS NOT NULL ORDER BY onset_tick, actuator_ordinal"""
_KEYS = "SELECT onset, local_key FROM tHarmony WHERE movement = ? ORDER BY onset"
_METRE = "SELECT time_num, time_den FROM vMovement WHERE ID = ?"


def _beat(num: int, den: int) -> float:
    """One metric beat in whole notes: the dotted beat of a compound metre, else 1/den."""
    compound = num % COMPOUND_GROUP == 0 and num > COMPOUND_GROUP
    return (COMPOUND_GROUP if compound else 1) / den


def _minor_tonic_at(keys: list[tuple[float, str]], onset: float) -> int | None:
    """The local minor key's tonic pitch class at *onset*, or None in a major window."""
    i = bisect.bisect_right([k[0] for k in keys], onset) - 1
    if i < 0:
        return None
    root, _, mode = keys[i][1].rpartition(" ")
    assert mode in ("major", "minor"), f"tHarmony local_key {keys[i][1]!r}: mode {mode!r}"
    return name_to_pc(root) if mode == "minor" else None


def _shape(raised: tuple, natural: tuple, after: tuple | None, beat: float) -> str:
    """The pair's class (module docstring); notes are (onset, duration, midi, voice)."""
    if raised[0] < natural[0] + natural[1] and natural[0] < raised[0] + raised[1]:
        return "simultaneous"
    if after is None or after[0] - raised[0] > beat:
        return "held"
    return "up" if after[2] - raised[2] in STEP_UP else "other"


def measure(conn: sqlite3.Connection, movement: int) -> Counter:
    """The movement's pair counts by (degree, shape, which first)."""
    num, den = conn.execute(_METRE, (movement,)).fetchone()
    beat = _beat(int(num), int(den))
    keys = [(float(o), str(k)) for o, k in conn.execute(_KEYS, (movement,))]
    notes = [(float(o), float(d), int(m), int(v)) for o, d, m, v in conn.execute(_NOTES, (movement,))]
    by_voice: dict[int, list[tuple]] = {}
    for n in notes:
        by_voice.setdefault(n[3], []).append(n)
    counts: Counter = Counter()
    for voice, line in by_voice.items():
        for i, r in enumerate(line):
            tonic = _minor_tonic_at(keys, r[0])
            if tonic is None or (r[2] - tonic) % 12 not in RAISED:   # lawcheck: L028 pitch-class wrap
                continue
            degree = RAISED[(r[2] - tonic) % 12]                     # lawcheck: L028 pitch-class wrap
            after = line[i + 1] if i + 1 < len(line) else None
            for other, other_line in by_voice.items():
                if other == voice:
                    continue
                for n in other_line:
                    if abs(n[0] - r[0]) > beat or NATURAL.get((n[2] - tonic) % 12) != degree:  # lawcheck: L028 pitch-class wrap
                        continue
                    first = "raised_first" if r[0] <= n[0] else "natural_first"
                    counts[(degree, _shape(r, n, after, beat), first)] += 1
    return counts


def main(argv: list[str]) -> int:
    db = Path(argv[0]) if argv else DEFAULT_DB
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    total: Counter = Counter()
    for slice_name in SLICES:
        for movement, work in sorted(slice_movements(conn=conn, db=str(db), slice_name=slice_name).items(),
                                     key=lambda kv: kv[1]):
            counts = measure(conn, movement)
            total += counts
            if counts:
                print(f"{slice_name} {work}: " + ", ".join(f"{d}/{s}/{f} {n}" for (d, s, f), n in sorted(counts.items())))
    print("TOTAL: " + ", ".join(f"{d}/{s}/{f} {n}" for (d, s, f), n in sorted(total.items())))
    shapes: Counter = Counter()
    for (_d, s, _f), n in total.items():
        shapes[s] += n
    print("BY SHAPE: " + ", ".join(f"{s} {n}" for s, n in sorted(shapes.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
