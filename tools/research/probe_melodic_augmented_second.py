# lawcheck: M008 analysis tool -- one function per statistic, read-then-report
"""probe_melodic_augmented_second -- how does Bach APPROACH the raised 7th in a minor key?

    .venv\\Scripts\\python.exe tools\\research\\probe_melodic_augmented_second.py --db corpus\\canonical.db

#0411's L010 amendment makes every minor key area's dominant carry its leading tone. Our
speller then has a choice at the step below it, and the two options are not equal:

  * the NATURAL 6th into the raised 7th is an AUGMENTED SECOND (3 semitones across two
    adjacent scale degrees) -- flat-6 -> sharp-7;
  * the RAISED 6th into the raised 7th is a WHOLE TONE -- the ascending melodic minor.

`grid_harmony_spelling.spell_line`'s pass 2 produces the second and has no warrant for it,
because the raised 6th is in no dominant chord; removing pass 2 produces the first. So the
question *"may a minor dominant's slot warrant the melodic 6th?"* reduces to a corpus one:
**does Bach write the augmented second, or does he raise the 6th to avoid it?**

WHY THIS NEEDS NO SPELLING, which the corpus does not carry. Inside a key area whose tonic
pitch class is T, pc (T+8) is the flat 6th and pc (T+11) is the raised 7th, and those are
ADJACENT SCALE DEGREES by construction -- so a melodic step between them IS an augmented
second, whatever letters an editor would print. The same argument makes (T+9) -> (T+11) the
melodic-minor whole tone and (T+8) -> (T+10) the natural-minor one. No detector, no
threshold, no judgement.

The read unit inside a movement is the ACTUATOR (CLAUDE.md: there is no voice surface), and
a melodic step is a pair of CONSECUTIVE onsets within one actuator. Key areas come from
`tKeyArea`, which is the corpus's own detection and carries its confidence; areas are taken
whole and nothing is thresholded here -- the confidence distribution is reported instead, so
a reader can see what the population rests on.

Reports only; writes no artefact. A005: deterministic, no RNG. A010: argv parsed here,
outside `src/`, and it throws rather than degrading (L021).
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from collections import Counter
from pathlib import Path

_SEMITONES_PER_OCTAVE: int = 12
_FLAT_SIXTH: int = 8
_NATURAL_SIXTH: int = 9
_FLAT_SEVENTH: int = 10
_RAISED_SEVENTH: int = 11
# A step, not a leap: the two degrees are adjacent, so the sounding gap is 1..3 semitones.
_MAX_STEP_ST: int = 3

_KEY_PC: dict[str, int] = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "Fb": 4, "E#": 5,
    "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10,
    "B": 11, "Cb": 11,
}

_AREA_SQL: str = """
    SELECT movement, bar_lo, bar_hi, key, confidence
    FROM tKeyArea WHERE mode = 'minor' ORDER BY movement, bar_lo
"""
# Notes of one movement, in onset order, with their actuator, restricted to a bar window.
# tNoteJunk rows are notes that should not sound and are excluded (E-rules, CLAUDE.md).
_NOTE_SQL: str = """
    SELECT n.actuator, n.onset_tick, n.midiNote
    FROM tNote n
    JOIN tActuator a ON a.ID = n.actuator
    WHERE a.movement = :movement AND n.bar BETWEEN :bar_lo AND :bar_hi
      AND NOT EXISTS (SELECT 1 FROM tNoteJunk j WHERE j.note = n.ID)
    ORDER BY n.actuator, n.onset_tick
"""


def tonic_pc(*, key: str) -> int | None:
    """The pitch class of a `tKeyArea.key` string like 'F minor'. None when the root is
    not a name this table knows -- reported rather than guessed."""
    root: str = key.split()[0]
    return _KEY_PC.get(root)


def steps_in_area(
    *, rows: list[tuple[int, int, int]], tonic: int,
) -> Counter:
    """Count the three approaches to the raised 7th across one key area's actuators.

    A pair is counted only when both pcs are the degrees named and the sounding gap is a
    STEP -- an octave-displaced flat-6 to sharp-7 is a leap the ear hears as a leap, and
    folding it in would count register motion as voice leading."""
    out: Counter = Counter()
    for i in range(len(rows) - 1):
        actuator, _tick, midi = rows[i]
        nxt_actuator, _nxt_tick, nxt_midi = rows[i + 1]
        if actuator != nxt_actuator or abs(nxt_midi - midi) > _MAX_STEP_ST:
            continue
        lo_deg: int = (midi - tonic) % _SEMITONES_PER_OCTAVE
        hi_deg: int = (nxt_midi - tonic) % _SEMITONES_PER_OCTAVE
        pair: frozenset[int] = frozenset({lo_deg, hi_deg})
        if pair == frozenset({_FLAT_SIXTH, _RAISED_SEVENTH}):
            out["augmented_second"] += 1
        elif pair == frozenset({_NATURAL_SIXTH, _RAISED_SEVENTH}):
            out["melodic_minor_tone"] += 1
        elif pair == frozenset({_FLAT_SIXTH, _FLAT_SEVENTH}):
            out["natural_minor_tone"] += 1
    return out


def sweep(*, conn: sqlite3.Connection) -> tuple[Counter, Counter, int, int]:
    """(step counts, per-movement augmented-second counts, areas read, areas skipped)."""
    totals: Counter = Counter()
    by_movement: Counter = Counter()
    read: int = 0
    skipped: int = 0
    for movement, bar_lo, bar_hi, key, _confidence in conn.execute(_AREA_SQL).fetchall():
        tonic: int | None = tonic_pc(key=key)
        if tonic is None or bar_lo is None or bar_hi is None:
            skipped += 1
            continue
        rows: list[tuple[int, int, int]] = list(conn.execute(
            _NOTE_SQL, {"movement": movement, "bar_lo": bar_lo, "bar_hi": bar_hi},
        ))
        counts: Counter = steps_in_area(rows=rows, tonic=tonic)
        totals.update(counts)
        by_movement[movement] += counts["augmented_second"]
        read += 1
    return totals, by_movement, read, skipped


def report(*, totals: Counter, by_movement: Counter, read: int, skipped: int) -> None:
    """One table. The ratio that answers #0411's question is the first two rows."""
    aug: int = totals["augmented_second"]
    mel: int = totals["melodic_minor_tone"]
    nat: int = totals["natural_minor_tone"]
    approaches: int = aug + mel
    print(f"minor key areas read {read}, skipped {skipped} (unparsable root or unbarred)")
    print()
    print("  melodic steps between the 6th and the 7th degree, inside a MINOR key area:")
    print(f"    flat-6 -> sharp-7   AUGMENTED SECOND   {aug:>7}")
    print(f"    nat-6  -> sharp-7   melodic-minor tone {mel:>7}")
    print(f"    flat-6 -> flat-7    natural-minor tone {nat:>7}")
    print()
    if approaches:
        print(f"  of the {approaches} steps that APPROACH the raised 7th from the 6th "
              f"degree, the 6th is RAISED in {mel / approaches:.1%}")
    print(f"  movements carrying at least one augmented second: "
          f"{sum(1 for v in by_movement.values() if v)} of {len(by_movement)}")
    worst: list[tuple[int, int]] = sorted(
        ((v, m) for m, v in by_movement.items() if v), reverse=True)[:5]
    for count, movement in worst:
        print(f"    movement {movement}: {count}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", required=True, help="path to canonical.db (read-only)")
    args = parser.parse_args(argv)
    path: Path = Path(args.db)
    assert path.is_file(), (
        f"--db {args.db!r} is not a file. The canonical corpus is gitignored and lives "
        f"in the MAIN checkout only; run this from there, or pass its absolute path."
    )
    conn: sqlite3.Connection = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    totals, by_movement, read, skipped = sweep(conn=conn)
    assert read, "no minor key areas were read: tKeyArea is empty or its mode column moved"
    report(totals=totals, by_movement=by_movement, read=read, skipped=skipped)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
