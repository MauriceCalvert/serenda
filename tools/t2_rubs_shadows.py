# lawcheck: M008 analysis tool -- T1d.2c: the trio's treble RUBS and every pair's OCTAVE SHADOWS, Bach beside ours
"""t2_rubs_shadows -- the two woven-veto hits T1d.2c adds, counted on Bach's trio sonatas and on our pieces.

The SHADOW is the veto's own predicate (`weave.weave_veto.octave_shadows`, every pair), so evidence and gate are one
definition (L017). The RUB -- the trebles a unison or a second apart at `RUB_POINTS` consecutive subdivision points,
on the checker's grid walk -- is a diagnostic only: built as a veto hit it refused whole subjects and was withdrawn
(T2.md, T1d.2c), so it lives here and nowhere in the gate. Bach: the reviewed part map's `trio_sonata`
movements (BWV 1039, 1079; `data/selection/part_map.yaml`), canonical.db through `vNoteStrict`, each part reduced to
one line (its top pitch per onset, held to the next onset). Ours: `.note` files (tracks 0, 1 the trebles, 2 the
bass). Prints each hit's bar; a diagnostic for the design (output/nvoice_parts/t2/T2.md), never a target.

    .venv\\Scripts\\python.exe tools\\t2_rubs_shadows.py [piece.note ...]
"""
from __future__ import annotations

import csv
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

import yaml

from checker.piece_checker_beat_octaves import grid_verticals_for_pair
from common.domain import Note
from theory.metre_beats import subdivision_length
from weave.weave_veto import octave_shadows

DB = Path("D:/projects/serenda/corpus/canonical.db")
PART_MAP = Path(__file__).resolve().parent.parent / "data" / "selection" / "part_map.yaml"
ROLES = {"treble_1": 0, "treble_2": 1, "bass": 2}
TICKS = 960          # the limit_denominator a corpus float onset is read back to
RUB_SEMITONES = 2    # a unison or a second ...
RUB_POINTS = 3       # ... at this many consecutive subdivision points


Row = tuple[Fraction, Fraction, int]


def rubs(*, notes: list[Note], metre: tuple[int, int]) -> list[Fraction]:
    """The start of every run of RUB_POINTS consecutive subdivision points at which the trebles (0, 1) both sound
    within RUB_SEMITONES of each other; a point where either is silent breaks the run."""
    step = subdivision_length(metre=metre)
    a = sorted((n for n in notes if n.voice == 0), key=lambda n: n.onset)
    b = sorted((n for n in notes if n.voice == 1), key=lambda n: n.onset)
    starts: list[Fraction] = []
    run: list[Fraction] = []
    for v in grid_verticals_for_pair(va=0, vb=1, a_notes=a, b_notes=b, metre=metre, step=step):
        close = abs(v.na.pitch - v.nb.pitch) <= RUB_SEMITONES
        run = (run + [v.t] if run and v.t - run[-1] == step else [v.t]) if close else []
        if len(run) == RUB_POINTS:
            starts.append(run[0])
    return starts


def _line(rows: list[Row], voice: int) -> list[Note]:
    """One monophonic line: the top pitch at each onset, held no further than the next onset."""
    top: dict[Fraction, Row] = {}
    for row in rows:
        if row[0] not in top or row[2] > top[row[0]][2]:
            top[row[0]] = row
    onsets = sorted(top)
    ends = onsets[1:] + [None]
    return [Note(pitch=top[o][2], onset=o, duration=min(top[o][1], e - o) if e is not None else top[o][1],
                 voice=voice, degree=1) for o, e in zip(onsets, ends)]


def _bach() -> list[tuple[str, list[Note], tuple[int, int]]]:
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    out = []
    for m in yaml.safe_load(PART_MAP.read_text(encoding="utf-8"))["movements"]:
        address = m["address"].get("canonical")
        if m["formation"] != "trio_sonata" or not address:
            continue
        found = conn.execute("SELECT ID, time_num, time_den FROM vMovement WHERE catalog = ? AND catalog_number = ? "
                             "AND ordinal = ?", (address[0], str(address[1]), int(address[2]))).fetchone()
        assert found, f"no preferred movement for {address}"
        role = {p["actuator"]: ROLES[p["name"]] for p in m["parts"] if p["name"] in ROLES}
        rows: dict[int, list[Row]] = {v: [] for v in ROLES.values()}
        for o, d, p, a in conn.execute("SELECT rawOffset, Duration, midiNote, actuator_ordinal FROM vNoteStrict "
                                       "WHERE movement = ? AND Duration IS NOT NULL", (found[0],)):
            if int(a) in role:
                rows[role[int(a)]].append((Fraction(o).limit_denominator(TICKS), Fraction(d).limit_denominator(TICKS),
                                           int(p)))
        notes = [n for v, r in rows.items() for n in _line(r, v)]
        out.append((f"BWV {address[1]}/{address[2]}", notes, (int(found[1]), int(found[2]))))
    return out


def _ours(path: Path) -> tuple[str, list[Note], tuple[int, int]]:
    rows: dict[int, list[Row]] = {v: [] for v in ROLES.values()}
    with path.open(encoding="utf-8") as handle:
        for r in csv.DictReader(handle):
            rows[int(r["track"])].append((Fraction(r["offset"]), Fraction(r["duration"]), int(r["midi"])))
    return path.name, [n for v, r in rows.items() for n in _line(r, v)], (4, 4)


def measure(label: str, notes: list[Note], metre: tuple[int, int]) -> str:
    bar = Fraction(metre[0], metre[1])
    bars = int(max(n.onset for n in notes) // bar) + 1
    rub = [int(t // bar) + 1 for t in rubs(notes=notes, metre=metre)]
    shadow = [(int(t // bar) + 1, a, b) for t, a, b in octave_shadows(notes=notes, metre=metre)]
    return (f"{label}: {bars} bars; treble rubs {len(rub)} ({10 * len(rub) / bars:.2f}/10 bars) at {rub}; "
            f"octave shadows {len(shadow)} at {shadow}")


def main(argv: list[str]) -> int:
    for label, notes, metre in _bach():
        print(measure(label, notes, metre))
    for arg in argv:
        print(measure(*_ours(Path(arg))))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
