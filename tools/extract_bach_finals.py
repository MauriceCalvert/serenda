"""Extract Bach's final-cadence gestures into a retrieval vocabulary.

The cadence writer stops stamping hand-written clausulae and instead draws a
REAL Bach final (operator ruling 2026-08-21): the vocabulary is the corpus's
`is_final` cadences, filtered to the ones appropriate for a piece's last bars
and seed-selected among them. This tool builds that vocabulary once from
`canonical.db` and writes it as a checked-in JSON library the planner reads at
compose time (compose never touches the gitignored corpus DB).

Per final it stores the OUTER-VOICE framework (lowest + highest sounding line)
of the closing window -- that pair IS the cadential clausula, and reduces any
texture to the two lines a two-voice invention needs. Each note is kept as an
absolute MIDI pitch beside the movement's tonic, so a consumer transposes by a
pitch-class delta and octave-seats without losing the gesture's own intervals
(chromatic leading tones included). Parsing/feature helpers live in
bach_finals_features (M008 split).

Usage (from a checkout with the corpus DB, e.g. the main checkout path):
    python tools/extract_bach_finals.py --db <path/to/canonical.db> --out data/cadences/bach_finals.json
"""

import argparse
import json
from pathlib import Path
from sqlite3 import Connection, connect
from statistics import median

from bach_finals_features import (
    WINDOW_BARS,
    is_dyadic,
    mode,
    outer_lines,
    tonic_pc,
)


def _window(notes: list[tuple[float, float, int]], bar_whole: float
            ) -> list[tuple[float, float, int]]:
    """The last WINDOW_BARS bars, each sustained-in note clipped to the window
    start so the gesture is exactly that span (onsets normalise into it)."""
    end: float = max(o + d for o, d, _ in notes)
    start: float = end - WINDOW_BARS * bar_whole
    clipped: list[tuple[float, float, int]] = []
    for o, d, m in notes:
        if o + d > start:
            onset: float = max(o, start)
            clipped.append((round(onset - start, 6), round(o + d - onset, 6), m))
    return clipped


def _final_gesture(conn: Connection, movement_id: int, key: str,
                   metre: tuple[int, int]) -> dict | None:
    """One library entry for a movement's closing window, or None when it is not
    a usable two-line gesture (fragmentary, monophonic, or triplet-timed)."""
    rows = list(conn.execute(
        "select Offset, Duration, midiNote from vNoteStrict "
        "where movement=? and Offset is not null and Duration is not null "
        "order by Offset", (movement_id,)))
    if len(rows) < 4:
        return None
    notes: list[tuple[float, float, int]] = [
        (float(o), float(d), int(m)) for o, d, m in rows]
    window: list[tuple[float, float, int]] = _window(notes, metre[0] / metre[1])
    if len(window) < 2:
        return None
    hi, lo = outer_lines(window)
    # Distinctness gates out solo/monophonic finals that slip past the actuator
    # count (a solo movement notated in two tracks): if the two frame lines
    # coincide almost everywhere there is no cadence PAIR, only a line doubled.
    distinct: float = sum(1 for a, b in zip(hi, lo) if a[2] != b[2]) / len(hi)
    if distinct < 0.5:
        return None
    # Dyadic timing only: a triplet/irregular gesture drifts into overlapping
    # frames, breaks the dyadic .note writer, and is the wrong running surface.
    if not is_dyadic([v for o, d, _ in window for v in (o, d)]):
        return None
    return {
        "movement_id": movement_id,
        "mode": mode(key),
        "metre": [metre[0], metre[1]],
        "tonic_pc": tonic_pc(key),
        "subdivision": round(median(d for _, d, _ in window), 6),
        "distinctness": round(distinct, 3),
        # The soprano's own range: a genuine top voice moves within ~two octaves.
        # A thick-texture reduction leaves the HI line plunging onto inner voices
        # where the true soprano rests, blowing this up -- the separating signal.
        "hi_range": max(n[2] for n in hi) - min(n[2] for n in hi),
        "bars": WINDOW_BARS,
        "final_pc_hi": hi[-1][2] % 12,  # lawcheck: L028 pitch-class wrap
        "final_pc_lo": lo[-1][2] % 12,  # lawcheck: L028 pitch-class wrap
        "hi": hi,
        "lo": lo,
    }


def extract(db: Path) -> list[dict]:
    """Every `is_final` cadence's closing-window gesture, in movement order.

    An outer framework is only meaningful on genuine polyphony (actuators >= 2):
    a solo movement yields hi == lo, a line doubled. The source voice count is
    kept so a consumer can prefer a two-voice-native gesture."""
    conn: Connection = connect(str(db))
    finals = list(conn.execute(
        "select c.movement, m.catalog_number, m.time_num, m.time_den, m.key, m.actuators "
        "from tCadence c join vMovement m on m.ID = c.movement "
        "where c.is_final = 1 and m.key is not null and m.actuators >= 2 "
        "order by m.catalog_number"))
    library: list[dict] = []
    for movement_id, bwv, num, den, key, actuators in finals:
        assert num is not None and den is not None, f"movement {movement_id} has no metre"
        gesture = _final_gesture(
            conn=conn, movement_id=movement_id, key=key, metre=(int(num), int(den)))
        if gesture is None:
            continue
        gesture["bwv"] = str(bwv)
        gesture["voice_count"] = int(actuators)
        library.append(gesture)
    conn.close()
    return library


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    library: list[dict] = extract(db=args.db)
    payload = {"source": "canonical.db", "count": len(library), "finals": library}
    args.out.write_text(json.dumps(payload, indent=1), encoding="ascii")
    print(f"wrote {len(library)} final gestures to {args.out}")


if __name__ == "__main__":
    main()
