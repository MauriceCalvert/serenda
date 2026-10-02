# lawcheck: M008 analysis tool -- T1d.2b: how often the trio's two trebles strike onto the pitch the other sounds
"""t2_treble_strikes -- the trebles' SHARED-PITCH STRIKES, Bach's trio sonatas beside our trio-sonata pieces.

Bob refused our trio pieces for one systematic fault (output/nvoice_parts/t2/T2.md): a treble STRIKES the pitch the
other treble is sounding -- usually at a strong beat, the other holding -- and the two park inside a few semitones.
This counts, per movement: every onset of one treble on the exact pitch the other treble sounds at that moment
(`strikes`), those on a STRONG beat (beat 1, or the half bar in an even metre), and `parked` bars (both trebles inside
4 semitones of each other for the whole bar's shared sounding). Rates per 10 bars. Bach: the reviewed part map's
`trio_sonata` movements (BWV 1039, 1079; `data/selection/part_map.yaml`), canonical.db through `vNoteStrict`. Ours:
`.note` files (tracks 0, 1 the trebles). A diagnostic for the design, never a target.

    .venv\\Scripts\\python.exe tools\\t2_treble_strikes.py [piece.note ...]
"""
from __future__ import annotations

import csv
import sqlite3
import sys
from pathlib import Path

import yaml

DB = Path("D:/projects/serenda/corpus/canonical.db")
PART_MAP = Path(__file__).resolve().parent.parent / "data" / "selection" / "part_map.yaml"
PARK_SEMITONES = 4
Note = tuple[float, float, int, int, int, float]     # onset, end, midi, voice (0/1 trebles), bar, beat


def _bach() -> list[tuple[str, list[Note], int]]:
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    rows = yaml.safe_load(PART_MAP.read_text(encoding="utf-8"))["movements"]
    out = []
    for m in rows:
        address = m["address"].get("canonical")
        if m["formation"] != "trio_sonata" or not address:
            continue
        found = conn.execute("SELECT ID, time_num FROM vMovement WHERE catalog = ? AND catalog_number = ? AND "
                             "ordinal = ?", (address[0], str(address[1]), int(address[2]))).fetchone()
        assert found, f"no preferred movement for {address}"
        trebles = {p["actuator"]: i for i, p in enumerate(m["parts"]) if p["name"].startswith("treble")}
        notes = [(float(o), float(o) + float(d), int(n), trebles[int(a)], int(b), float(bt))
                 for o, d, n, a, b, bt in conn.execute(
                     "SELECT rawOffset, Duration, midiNote, actuator_ordinal, bar, beat FROM vNoteStrict "
                     "WHERE movement = ? AND Duration IS NOT NULL", (found[0],)) if int(a) in trebles]
        out.append((f"BWV {address[1]}/{address[2]}", notes, int(found[1])))
    return out


def _ours(path: Path) -> tuple[str, list[Note], int]:
    with path.open(encoding="utf-8") as handle:
        notes = [(float(r["offset"]), float(r["offset"]) + float(r["duration"]), int(r["midi"]), int(r["track"]),
                  int(float(r["bar"])), float(r["beat"])) for r in csv.DictReader(handle) if int(r["track"]) < 2]
    return path.name, notes, 4


def measure(label: str, notes: list[Note], num: int) -> str:
    bars = max(n[4] for n in notes)
    by = {v: sorted(n for n in notes if n[3] == v) for v in (0, 1)}
    strikes = strong = 0
    for v in (0, 1):
        for on, _end, pitch, _voice, _bar, beat in by[v]:
            if not any(o <= on < e and p == pitch for o, e, p, *_ in by[1 - v]):
                continue
            strikes += 1
            strong += beat == 1.0 or (num % 2 == 0 and beat == num / 2 + 1)
    parked = 0
    for bar in range(1, bars + 1):
        a = [n[2] for n in by[0] if n[4] == bar]
        b = [n[2] for n in by[1] if n[4] == bar]
        parked += bool(a and b) and max(a + b) - min(a + b) <= PARK_SEMITONES
    return (f"{label}: {bars} bars; shared-pitch strikes {10 * strikes / bars:.1f}/10 bars, on strong beats "
            f"{10 * strong / bars:.1f}/10 bars; parked bars {parked}")


def main(argv: list[str]) -> int:
    for label, notes, num in _bach():
        print(measure(label, notes, num))
    for arg in argv:
        print(measure(*_ours(Path(arg))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
