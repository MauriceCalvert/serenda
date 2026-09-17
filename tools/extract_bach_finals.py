"""Extract Bach's final-cadence gestures into a retrieval vocabulary.

The cadence writer stops stamping hand-written clausulae and instead draws a
REAL Bach final (operator ruling 2026-08-21): the vocabulary is the corpus's
`is_final` cadences, filtered to the ones appropriate for a piece's last bars
and seed-selected among them. This tool builds that vocabulary once from
`canonical.db` and writes it as a checked-in JSON library the planner reads at
compose time (compose never touches the gitignored corpus DB).

Per final it stores the OUTER-VOICE framework (lowest + highest sounding line)
of the closing window -- that pair IS the cadential clausula, from ALL of Bach's
polyphony (`actuators >= 2`) for a rich vocabulary. But an outer-voice reduction of
a 3-5-voice final can drop the inner voices that EXCUSE a fault, minting an illegal
2-voice fragment; so each gesture is passed through the piece checker and the ILLEGAL
ones are DROPPED (operator ruling 2026-08-28: n-voice source, fit filter, delete
illegal results). Illegal = a checker ERROR (an out-of-range seat, an unplayable
leap, a literal repeat) -- NOT a parallel/crossing/unison, which are Bach-legal
warnings (checker_bach_calibration.md), so a real 2-voice parallel keeps its final.
Each note is kept as an
absolute MIDI pitch beside the movement's tonic, so a consumer transposes by a
pitch-class delta and octave-seats without losing the gesture's own intervals
(chromatic leading tones included). Parsing/feature helpers live in
bach_finals_features (M008 split).

Usage (from a checkout with the corpus DB, e.g. the main checkout path):
    python tools/extract_bach_finals.py --db <path/to/canonical.db> --out data/cadences/bach_finals.json
"""

import argparse
import json
from fractions import Fraction
from pathlib import Path
from sqlite3 import Connection, connect
from statistics import median

from checker.piece_checker import check_piece
from common.domain import Note
from cadence.finals_geometry import strata_from_window, verticals, voice_lines

from bach_finals_features import (
    WINDOW_BARS,
    is_dyadic,
    mode,
    tonic_pc,
)
from bach_finals_window import actuated_window, body_currency, sounding_rows


def _final_gesture(conn: Connection, movement_id: int, key: str,
                   metre: tuple[int, int]) -> dict | None:
    """One library entry for a movement's closing window, or None when it is not
    a usable gesture (fragmentary, monophonic, or triplet-timed).

    The window is stored two ways: the true per-actuator VOICES (`finals_geometry.voice_lines`, the
    source of every retrieved close) and the sounding VERTICALS (a projection kept as the readable
    artefact). The DROP gates (distinctness, dyadic timing, legality below) and `hi_range` are
    evaluated on the two-voice OUTER strata -- `strata_from_window(window, 2)`, rejoined by note
    identity (#0352); reducing the stored verticals instead would judge a held note as a run of
    re-attacks. Since #0394 a two-voice piece sounds the LANDING voices instead
    (`finals_geometry.landing_voice_lines`), which end on the same two notes and are identical wherever
    the strata never change voice. Measured over this vocabulary (#0394): no landing pair of an
    admitted final is illegal, and no admitted final's landing soprano is wider than the `hi_range`
    bound. Judging these gates on the landing voices themselves is a re-mine (#0425)."""
    rows = list(conn.execute(
        "select n.actuator, n.Offset, n.Duration, n.midiNote, n.onset_tick, n.release_tick, f.ppq "
        "from vNoteStrict n "
        "join tActuator a on a.ID = n.actuator "
        "join tMovement mv on mv.ID = a.movement "
        "join tFile f on f.ID = mv.file "
        "where n.movement=? and n.Offset is not null "
        "order by n.Offset", (movement_id,)))
    if len(rows) < 4:
        return None
    notes: list = sounding_rows(rows, metre[0] / metre[1])
    awindow: list = actuated_window(notes, metre[0] / metre[1])
    window: list[tuple[float, float, int]] = [(o, d, m) for _a, o, d, m in awindow]
    if len(window) < 2:
        return None
    voices: tuple = voice_lines(awindow)
    vert: list = verticals(window)
    hi, lo = strata_from_window(window, 2)
    # Distinctness gates out solo/monophonic finals that slip past the actuator
    # count (a solo movement notated in two tracks): if the two frame lines
    # coincide almost everywhere there is no cadence PAIR, only a line doubled.
    # Measured PER ATTACK off the verticals, never by zipping the two strata: since #0352 the
    # strata rejoin held notes independently, so hi and lo have different lengths and zipping
    # them would pair unrelated positions and divide by the wrong denominator.
    distinct: float = sum(1 for _o, _s, p in vert if p[0] != p[-1]) / len(vert)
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
        # The window's MEDIAN note: descriptive only -- how far the close broadens. No draw gates on
        # it: a median folds the held arrival into the motion, so it read Bach's ordinary broadened
        # close after a 16th body (median an 8th in 86 of the 209 such finals) as a slow one.
        "subdivision": round(median(d for _, d, _ in window), 6),
        # The BODY the running-final draw gates on (`cadence.finals_surface`, common.currency): the
        # currency of the music this final closes. The close's own motion is judged at the draw, on
        # the lines a piece stamps.
        "body_currency": body_currency(notes, metre[0] / metre[1]),
        "distinctness": round(distinct, 3),
        # The soprano's own range: a genuine top voice moves within ~two octaves.
        # A thick-texture reduction leaves the HI line plunging onto inner voices
        # where the true soprano rests, blowing this up -- the separating signal.
        "hi_range": max(n[2] for n in hi) - min(n[2] for n in hi),
        "bars": WINDOW_BARS,
        "final_pc_hi": hi[-1][2] % 12,  # lawcheck: L028 pitch-class wrap
        "final_pc_lo": lo[-1][2] % 12,  # lawcheck: L028 pitch-class wrap
        # The stored window: per attack (onset, span, [sounding midi top->bottom]). The two-voice
        # draw reduces it to the outer pair, unchanged.
        "verticals": [
            [round(onset, 6), round(span, 6), list(pitches)] for onset, span, pitches in vert],
        # The true per-actuator voices, register-sorted top -> bottom (each note onset, dur, midi).
        # The source of a three-or-more-voice close: coherent lines where the strata reduction jumps.
        "voices": [
            [[round(o, 6), round(d, 6), m] for o, d, m in line] for line in voices],
    }


def _arrives(gesture: dict) -> bool:
    """True when the stored close actually ARRIVES: the frame's bass lands on the movement's tonic.

    The legality gate (#0343) judges counterpoint and says nothing about WHERE the music lands, so a
    mis-keyed or mis-windowed movement entered the vocabulary as a "final" closing somewhere else --
    BWV 528 read [7,7,7], BWV 1000 [2,4,9], BWV 543 [8,2,2] (pitch classes over the stored tonic).
    Every one was then refused at the draw by `_closes_rooted_triad`, invisibly, after being counted
    as vocabulary. D010: the miner PREVENTS, the draw's guard only detects -- so it is refused here,
    counted and named, rather than silently thinning every draw's pool.
    """
    return (gesture["final_pc_lo"] - gesture["tonic_pc"]) % 12 == 0  # lawcheck: L028 pitch-class wrap


_CHECKABLE_DENOM: frozenset[int] = frozenset({2, 4, 8})


def _is_legal(gesture: dict) -> bool:
    """True unless the gesture's two lines carry a checker ERROR. The outer-voice reduction of a
    thick texture plunges a line out of range or into an unplayable internal leap -- an illegal
    2-voice fragment -- so it is dropped. parallel_perfect / voice_crossing / voice_unison are NOT
    errors (Bach-legal warnings, checker_bach_calibration.md), so a REAL 2-voice parallel keeps its
    final. A gesture whose metre the checker cannot take (denominator not 2/4/8) is KEPT unjudged --
    the extraction's own dyadic/distinctness fit filter already vetted its shape."""
    num, den = gesture["metre"]
    if den not in _CHECKABLE_DENOM:
        return True
    hi, lo = strata_from_window(
        [(o, d, m) for line in gesture["voices"] for o, d, m in line], 2)
    notes: list[Note] = [
        Note(pitch=int(m), onset=Fraction(o).limit_denominator(1024),
             duration=Fraction(d).limit_denominator(1024) or Fraction(1, 64), voice=v, degree=1)
        for v, line in ((0, hi), (1, lo)) for o, d, m in line]
    return not any(f.severity == "error" for f in check_piece(notes=notes, metre=(num, den)))


def extract(db: Path) -> list[dict]:
    """Every `is_final` cadence's closing-window gesture, in movement order.

    Sources ALL of Bach's polyphony (`actuators >= 2`) for a rich vocabulary, then DROPS the ones
    whose outer-voice framework is an illegal 2-voice fragment (`_is_legal` -- the checker's own
    error verdict). A reduction of a 3-5-voice final can plunge a line out of range / into an
    unplayable leap once its inner voices are gone; those are deleted (operator ruling 2026-08-28:
    n-voice source, fit filter, delete illegal). `voice_count` is kept so a consumer can still
    prefer a two-voice-native gesture. The drop count is printed."""
    conn: Connection = connect(str(db))
    finals = list(conn.execute(
        "select c.movement, m.catalog_number, m.time_num, m.time_den, m.key, m.actuators "
        "from tCadence c join vMovement m on m.ID = c.movement "
        "where c.is_final = 1 and m.key is not null and m.actuators >= 2 "
        "order by m.catalog_number"))
    library: list[dict] = []
    illegal: int = 0
    unarrived: list[str] = []
    for movement_id, bwv, num, den, key, actuators in finals:
        assert num is not None and den is not None, f"movement {movement_id} has no metre"
        gesture = _final_gesture(
            conn=conn, movement_id=movement_id, key=key, metre=(int(num), int(den)))
        if gesture is None:
            continue
        gesture["bwv"] = str(bwv)
        gesture["voice_count"] = int(actuators)
        if not _arrives(gesture):
            unarrived.append(f"BWV {bwv} (mvt {movement_id})")
            continue
        if not _is_legal(gesture):
            illegal += 1
            continue
        library.append(gesture)
    conn.close()
    print(f"dropped {illegal} illegal finals (checker errors: out-of-range / unplayable leap / "
          f"literal repeat -- reduction artefacts)")
    print(f"dropped {len(unarrived)} finals that do not ARRIVE (frame bass off the tonic): "
          f"{', '.join(unarrived[:12])}{' ...' if len(unarrived) > 12 else ''}")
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
