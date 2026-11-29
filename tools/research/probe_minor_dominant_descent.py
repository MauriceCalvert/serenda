# lawcheck: M008 analysis tool -- one function per statistic, read-then-report
"""probe_minor_dominant_descent -- how does Bach spell a line FALLING from the 7th degree over a minor dominant?

    .venv\\Scripts\\python.exe tools\\research\\probe_minor_dominant_descent.py --db <main>\\corpus\\canonical.db

His R23 (2026-10-05, plan_fidelity_spec.md S11/S22): "a minor D slot sounds its leading tone". Our speller
(`theory.grid_harmony_spelling.spell_lines`) loses it when one line falls from the leading tone by step: the fall
to the flat 6th is an augmented second, L007 reverts that note to the natural ("natural 6/7 in descent"), and OD-3's
one-mode-per-slot suppression then takes every other raise of the pitch class in the slot. Three rules meet there
(L007's descent, OD-3's no false relation, R23's leading tone), so the question is Bach's: over a minor dominant,
what does the falling line write?

A DOMINANT MOMENT is an onset at which the lowest sounding note is the key area's 5th degree (T+7) or its raised 7th
(T+11): V in root position or first inversion, read from the bass alone, no chord detector. A FALL is two consecutive
onsets of one actuator, the first on the 7th degree (T+10 natural or T+11 raised), the second a step below on the 6th
(T+8 flat or T+9 raised), the first attacked at a dominant moment. Counted, by spelling:

  * raised 7 -> raised 6   (T+11 -> T+9): the descending melodic minor over V, no augmented second
  * raised 7 -> flat 6     (T+11 -> T+8): the augmented second, falling
  * natural 7 -> flat 6    (T+10 -> T+8): the leading tone dropped in that line
  * natural 7 -> raised 6  (T+10 -> T+9): reported for completeness

and, for every natural-7 fall, whether ANOTHER actuator sounds the raised 7th (T+11) within the same beat (a false
relation, which OD-3 forbids), and every fall whose bass then resolves 5 -> 1 in its own actuator (a V -> i read off
the bass). Key areas are `tKeyArea`'s, preferred movements only, taken whole. Reports only; writes no artefact.

MEASURED 2026-10-06 (11,507 minor key areas, plan_fidelity_spec.md S23): 4,900 falls at a dominant bass -- raised 7
-> raised 6 51.6%, the augmented second 5.8%, natural 7 -> flat 6 30.2%; at a V -> i bass 167 / 12 / 185. A natural
7th falling sounds beside a raised 7th within the beat in 214 of 2,085. A005: deterministic. A010: argv parsed here, and it throws rather than degrading (L021).
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from collections import Counter
from pathlib import Path

_PCS: int = 12
_FIFTH: int = 7
_FLAT_SIXTH: int = 8
_RAISED_SIXTH: int = 9
_NATURAL_SEVENTH: int = 10
_RAISED_SEVENTH: int = 11
_MAX_STEP_ST: int = 3
_KEY_PC: dict[str, int] = {
    "C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "Fb": 4, "E#": 5, "F": 5, "F#": 6, "Gb": 6,
    "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11, "Cb": 11,
}
_AREA_SQL: str = """
    SELECT k.movement, k.bar_lo, k.bar_hi, k.key, m.time_num, m.time_den, f.ppq
    FROM tKeyArea k JOIN tMovement m ON m.ID = k.movement JOIN tFile f ON f.ID = m.file
    WHERE k.mode = 'minor' AND m.preferred = 1 ORDER BY k.movement, k.bar_lo
"""
_NOTE_SQL: str = """
    SELECT n.actuator, n.onset_tick, n.release_tick, n.midiNote
    FROM tNote n JOIN tActuator a ON a.ID = n.actuator
    WHERE a.movement = :movement AND n.bar BETWEEN :bar_lo AND :bar_hi
      AND NOT EXISTS (SELECT 1 FROM tNoteJunk j WHERE j.note = n.ID)
    ORDER BY n.onset_tick, n.actuator
"""
_LABELS: dict[tuple[int, int], str] = {
    (_RAISED_SEVENTH, _RAISED_SIXTH): "raised 7 -> raised 6 (melodic over V)",
    (_RAISED_SEVENTH, _FLAT_SIXTH): "raised 7 -> flat 6 (augmented second)",
    (_NATURAL_SEVENTH, _FLAT_SIXTH): "natural 7 -> flat 6 (leading tone dropped)",
    (_NATURAL_SEVENTH, _RAISED_SIXTH): "natural 7 -> raised 6",
}


def _bass_at(rows: list[tuple[int, int, int, int]], tick: int) -> int | None:
    sounding = [m for _a, on, off, m in rows if on <= tick < off]
    return min(sounding) if sounding else None


def _resolves_to_tonic(rows: list[tuple[int, int, int, int]], tick: int, tonic: int) -> bool:
    """The bass sounding at *tick* is the 5th degree and its own actuator's next note is the tonic: V -> i."""
    sounding = [(m, a, on) for a, on, off, m in rows if on <= tick < off]
    if not sounding:
        return False
    midi, actuator, on = min(sounding)
    if (midi - tonic) % _PCS != _FIFTH:
        return False
    nxt = next((m for a, o, _off, m in rows if a == actuator and o > on), None)
    return nxt is not None and (nxt - tonic) % _PCS == 0


def falls_in_area(*, rows: list[tuple[int, int, int, int]], tonic: int, beat: int) -> tuple[Counter, Counter]:
    """(falls by spelling, natural-7 falls by whether another actuator sounds the raised 7th within the beat)."""
    falls: Counter = Counter()
    relation: Counter = Counter()
    by_actuator: dict[int, list[tuple[int, int]]] = {}
    for actuator, on, _off, midi in rows:
        by_actuator.setdefault(actuator, []).append((on, midi))
    for actuator, line in by_actuator.items():
        for (on, midi), (_on2, nxt) in zip(line, line[1:]):
            if not 0 < midi - nxt <= _MAX_STEP_ST:
                continue
            key = ((midi - tonic) % _PCS, (nxt - tonic) % _PCS)
            if key not in _LABELS:
                continue
            bass = _bass_at(rows, on)
            if bass is None or (bass - tonic) % _PCS not in (_FIFTH, _RAISED_SEVENTH):
                continue
            falls[_LABELS[key]] += 1
            if _resolves_to_tonic(rows, on, tonic):
                relation['V -> i (bass 5 then 1): ' + _LABELS[key]] += 1
            if key[0] != _NATURAL_SEVENTH:
                continue
            lo, hi = on - beat, on + beat
            other = any(a != actuator and (m - tonic) % _PCS == _RAISED_SEVENTH and o < hi and lo < off
                        for a, o, off, m in rows)
            relation["raised 7th elsewhere within a beat" if other else "no raised 7th within a beat"] += 1
    return falls, relation


def sweep(*, conn: sqlite3.Connection) -> tuple[Counter, Counter, int]:
    falls: Counter = Counter()
    relation: Counter = Counter()
    read: int = 0
    for movement, bar_lo, bar_hi, key, num, den, ppq in conn.execute(_AREA_SQL).fetchall():
        tonic = _KEY_PC.get(key.split()[0])
        if tonic is None or bar_lo is None or bar_hi is None or not den or not ppq:
            continue
        rows = list(conn.execute(_NOTE_SQL, {"movement": movement, "bar_lo": bar_lo, "bar_hi": bar_hi}))
        f, r = falls_in_area(rows=rows, tonic=tonic, beat=ppq * 4 // den)
        falls.update(f)
        relation.update(r)
        read += 1
    return falls, relation, read


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", required=True, help="path to canonical.db (read-only)")
    args = parser.parse_args(argv)
    path = Path(args.db)
    assert path.is_file(), f"--db {args.db!r} is not a file: canonical.db lives in the MAIN checkout's corpus/"
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    falls, relation, read = sweep(conn=conn)
    assert read, "no minor key areas were read"
    total = sum(falls.values())
    print(f"minor key areas read {read}; falls from the 7th degree to the 6th at a dominant moment: {total}")
    for label in _LABELS.values():
        print(f"  {label:45s} {falls[label]:>6}  {falls[label] / total:6.1%}")
    print("natural-7 falls:")
    for k, v in sorted(relation.items()):
        print(f"  {k:45s} {v:>6}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
