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

WHERE THE WINDOW IS CUT is `bach_finals_window.closing_window`'s: the movement's last
WINDOW_BARS bars, ON THE BARLINE, off the corpus's own bar grid (operator ruling
2026-09-21, #0425). A movement whose window has no single bar length -- the metre changes
inside it -- is refused BY NAME and counted out (#0525), and the metre stored on an entry
is the WINDOW's, never the movement's head signature.

Usage (from a checkout with the corpus DB, e.g. the main checkout path):
    python tools/research/extract_bach_finals.py --db <path/to/canonical.db> --out data/cadences/bach_finals.json
"""

import argparse
import json
from collections.abc import Iterator
from pathlib import Path
from sqlite3 import Connection, connect
from statistics import median

from analysis.io.canonical_grid import movement_grid
from cadence.finals_geometry import strata_from_window, verticals, voice_lines

from bach_finals_features import (
    is_dyadic,
    mode,
    tonic_pc,
)
from bach_finals_gates import arrives, is_legal
from bach_finals_window import (
    ClosingWindow,
    actuated_window,
    body_currency,
    closing_window,
    sounding_rows,
)

_NOTE_SQL = (
    "select n.actuator, n.Offset, n.Duration, n.midiNote, n.onset_tick, n.release_tick, f.ppq "
    "from vNoteStrict n "
    "join tActuator a on a.ID = n.actuator "
    "join tMovement mv on mv.ID = a.movement "
    "join tFile f on f.ID = mv.file "
    "where n.movement=? and n.Offset is not null "
    "order by n.Offset")
# The movements the vocabulary is mined FROM: every `is_final` cadence of a keyed movement with at
# least two actuators. Stated once, because a reader resolving an entry back to its live source
# (`nvoice_finals_census.resolve_entry`) must search exactly this population and no wider -- a
# keyed movement outside it was never read, and may not even carry a bar grid. A RECITATIVE is refused (its
# catalogue title names it, written out or as `Recit.`): a secco close is a declamatory cadence over a held continuo, not a running final,
# and drawn as one it leaves a piece a hole where its close should be (dcml_programme.md S6: BWV 207/5, newly
# metred by S3, gave toccata G/1003 four stray treble notes for an ending).
FINAL_SOURCES_SQL: str = (
    "select c.movement, m.catalog_number, m.key, m.actuators "
    "from tCadence c join vMovement m on m.ID = c.movement "
    "where c.is_final = 1 and m.key is not null and m.actuators >= 2 "
    "and m.movement_title not like '%Recit%'")
# Fewer notes than this is a fragment, not a cadence: the outer frame needs two lines to read.
_MIN_MOVEMENT_NOTES: int = 4
_ONSET_TICK: int = 4    # the onset_tick column's position in _NOTE_SQL's row


def _movement_rows(conn: Connection, movement_id: int) -> list:
    """The movement's strict note surface in offset order -- the rows BOTH the window cut and the
    gesture are read from, so the two cannot be taken from different readings of the movement."""
    return list(conn.execute(_NOTE_SQL, (movement_id,)))


def _movement_window(conn: Connection, *, movement_id: int, rows: list) -> ClosingWindow | None:
    """The movement's closing window on the corpus's OWN bar grid (`analysis.io.canonical_grid`,
    the one definition -- L017), or None where no single bar length governs it (#0525)."""
    return closing_window(grid=movement_grid(conn, movement_id),
                          last_onset_tick=max(int(r[_ONSET_TICK]) for r in rows))


def movement_source(conn: Connection, *, movement_id: int) -> tuple[list, ClosingWindow | None] | None:
    """(the movement's rows, its native closing window), the window None where no single bar length governs its
    close (#0525), or None for a fragment (too few notes) -- what every per-movement reader (`movement_gesture`,
    `source_windows`, the re-barred cuts) starts from."""
    rows: list = _movement_rows(conn, movement_id)
    if len(rows) < _MIN_MOVEMENT_NOTES:
        return None
    return rows, _movement_window(conn, movement_id=movement_id, rows=rows)


def movement_gesture(conn: Connection, *, movement_id: int, key: str) -> dict | None:
    """One movement's library entry, or None where it yields none. `extract` runs the three steps
    itself so it can NAME each class of refusal; a caller that only wants the entry uses this."""
    source = movement_source(conn, movement_id=movement_id)
    return None if source is None or source[1] is None else final_gesture(
        source[0], movement_id=movement_id, key=key, window=source[1])


def source_windows(conn: Connection, *, unbarred: list[str]) -> Iterator[tuple[int, object, str, object, list,
                                                                                ClosingWindow]]:
    """(movement, BWV, key, actuators, rows, native window) for every final source movement in catalogue order. A
    fragment is skipped; a movement with no single bar length over its close is NAMED in *unbarred* (#0525)."""
    for movement_id, bwv, key, actuators in list(conn.execute(f"{FINAL_SOURCES_SQL} order by m.catalog_number")):
        source = movement_source(conn, movement_id=int(movement_id))
        if source is not None and source[1] is None:
            unbarred.append(f"BWV {bwv} (mvt {movement_id})")
        if source is not None and source[1] is not None:
            yield int(movement_id), bwv, str(key), actuators, source[0], source[1]


def final_gesture(rows: list, *, movement_id: int, key: str,
                  window: ClosingWindow) -> dict | None:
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
    notes: list = sounding_rows(rows, window)
    awindow: list = actuated_window(notes, window)
    flat: list[tuple[float, float, int]] = [(o, d, m) for _a, o, d, m in awindow]
    if len(flat) < 2:
        return None
    voices: tuple = voice_lines(awindow)
    vert: list = verticals(flat)
    hi, lo = strata_from_window(flat, 2)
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
    if not is_dyadic([v for o, d, _ in flat for v in (o, d)]):
        return None
    return {
        "movement_id": movement_id,
        "mode": mode(key),
        "metre": [window.num, window.den],
        "tonic_pc": tonic_pc(key),
        # The window's MEDIAN note: descriptive only -- how far the close broadens. No draw gates on
        # it: a median folds the held arrival into the motion, so it read Bach's ordinary broadened
        # close after a 16th body (median an 8th in 86 of the 209 such finals) as a slow one.
        "subdivision": round(median(d for _, d, _ in flat), 6),
        # The BODY the running-final draw gates on (`cadence.finals_surface`, common.currency): the
        # currency of the music this final closes. The close's own motion is judged at the draw, on
        # the lines a piece stamps.
        "body_currency": body_currency(notes, window),
        "distinctness": round(distinct, 3),
        # The soprano's own range: a genuine top voice moves within ~two octaves.
        # A thick-texture reduction leaves the HI line plunging onto inner voices
        # where the true soprano rests, blowing this up -- the separating signal.
        "hi_range": max(n[2] for n in hi) - min(n[2] for n in hi),
        "bars": window.bars,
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


def report_drops(*, illegal: int, unarrived: list[str], unbarred: list[str]) -> None:
    """Name and count every refusal. A refused movement is NAMED, never merely tallied: the
    2026-09-21 ruling on #0525 is that a movement with no single bar length is refused BY NAME and
    counted out of the population."""
    print(f"dropped {illegal} illegal finals (checker errors: out-of-range / unplayable leap / "
          f"literal repeat -- reduction artefacts)")
    print(f"dropped {len(unarrived)} finals that do not ARRIVE (frame bass off the tonic): "
          f"{', '.join(unarrived[:12])}{' ...' if len(unarrived) > 12 else ''}")
    print(f"refused {len(unbarred)} movements with no single bar length over their closing window "
          f"(a metre change inside it, or fewer than two bars of music): {', '.join(unbarred)}")


def gate(*, rows: list, movement_id: int, bwv: object, key: str, actuators: object, window: ClosingWindow,
         unarrived: list[str], label: str) -> tuple[dict | None, bool]:
    """(the entry, whether it was ILLEGAL) for one closing window -- the gates every window passes, a native or a
    re-barred cut (`extract_bach_finals_rebarred`). A close that does not ARRIVE is named in *unarrived* by *label*."""
    gesture = final_gesture(rows, movement_id=movement_id, key=key, window=window)
    if gesture is None:
        return None, False
    gesture.update(bwv=str(bwv), voice_count=int(actuators))
    if not arrives(gesture):
        unarrived.append(label)
        return None, False
    return (gesture, False) if is_legal(gesture) else (None, True)


def extract(db: Path) -> list[dict]:
    """Every `is_final` cadence's closing-window gesture, in movement order.

    Sources ALL of Bach's polyphony (`actuators >= 2`) for a rich vocabulary, then DROPS the ones
    whose outer-voice framework is an illegal 2-voice fragment (`bach_finals_gates.is_legal` -- the
    checker's own error verdict). A reduction of a 3-5-voice final can plunge a line out of range / into an
    unplayable leap once its inner voices are gone; those are deleted (operator ruling 2026-08-28:
    n-voice source, fit filter, delete illegal). `voice_count` is kept so a consumer can still
    prefer a two-voice-native gesture. Every drop is counted and the named ones listed.

    The movement's stored `time_num`/`time_den` is NOT read: a movement that changes metre has no
    single bar length, so the metre is the WINDOW's and comes from the bar grid with it (#0525)."""
    conn: Connection = connect(str(db))
    library: list[dict] = []
    illegal: int = 0
    unarrived: list[str] = []
    unbarred: list[str] = []
    for movement_id, bwv, key, actuators, rows, window in source_windows(conn, unbarred=unbarred):
        gesture, bad = gate(rows=rows, movement_id=movement_id, bwv=bwv, key=key, actuators=actuators,
                            window=window, unarrived=unarrived, label=f"BWV {bwv} (mvt {movement_id})")
        illegal += int(bad)
        if gesture is not None:
            library.append(gesture)
    conn.close()
    report_drops(illegal=illegal, unarrived=unarrived, unbarred=unbarred)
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
