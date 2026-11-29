"""Run the engine's own hard-fault checker over a REAL corpus movement (rung R6).

The ceiling measurement of the Bach-vs-engine divergence study: before asking why the
engine does not decide as Bach did, establish that its constraint set PERMITS what Bach
did. A fault here is a claim about the checker, not about Bach -- the precedent is
`@d27debab`, where nine R015 flags over clean 2-voice Bach turned out to be two engine
bugs (compound-metre strong beats, the appoggiatura) and one narrow rule.

Scope, stated because a silent partial check reads as a pass:
  * `spans=None` -- R016 span boundaries are not checked, and D012 severity has no cadence
    windows, so every `unprepared_dissonance` lands as a WARNING. Errors are therefore the
    honest headline and dissonance warnings the interesting reading;
  * `harmonic_grid=None` -- the L010 chromatic warrant and cross-relation checks do not
    run. They cannot: the grid is a PLANNED artefact and Bach's did not survive him. Any
    claim about chromatic licence needs the grid inferred first, which is separate work;
  * `voice_ranges=default_voice_ranges(notes)` on the pair input `PAIR_DEFAULT` (checker.pair_scope):
    every voice bounded by the default binding's body compass, the harpsichord's own, which is the
    right instrument for this repertoire (the checker holds no instrument of its own); and it checks
    every voice pair as one keyboard body, in index (= register) order.

VOICE IS ASSIGNED BY REGISTER, not by `tActuator.ordinal`, which is MIDI order and
explicitly not register (CLAUDE.md "Musical Analysis"). Voice 0 is the higher-sounding
actuator. The voice-crossing check reads voice 0 sounding below voice 1, so feeding it
ordinals would report crossings wherever a file happened to store the left hand first.

AN ACTUATOR IS NOT A VOICE, and that is the measurement, not an inconvenience. The engine's
`Note.voice` is a monophonic line -- `_assert_voices_monophonic` asserts it outright -- while
an actuator is one PRODUCER OF SOUND, a hand, which may sound two notes at once. Where a
movement double-stops there is no faithful mapping, and the three ways out are all worse
than refusing:

  * splitting an actuator's simultaneities into sub-voices INVENTS a voice surface. That
    is refused work, not deferred work: it was built, run corpus-wide, measured, and it
    degraded gait, contour and imitation alike (`canonical_corpus_spec.md` S4a);
  * keeping the top note of each chord DESTROYS the music being measured -- the ceiling
    would then be a ceiling on a reduction, not on Bach;
  * asserting kills the run, so one double-stopped movement costs the other fourteen.

So the refusal is served as a QUERY (`simultaneity_refusal`), the shape `barring` and
`vNoteStrict` already use for the corpus's other honest absences. The COUNT of movements
the engine's note domain cannot express is itself a result of rung R6.
"""
from __future__ import annotations

import sqlite3
from dataclasses import replace

from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.canonical_stream import signed_streams
from checker.pair_scope import PAIR_DEFAULT
from checker.piece_checker import check_piece
from checker.piece_checker_faults import PieceFault
from common.constants import PIECE_VALID_METRE_DENOMINATORS
from common.domain import Note
from driver_capability import default_voice_ranges


def voice_of(conn: sqlite3.Connection, movement_id: int) -> dict[int, int]:
    """Actuator id -> voice index, ordered by REGISTER (0 = highest-sounding): the map
    `movement_notes` gives every `Note.voice` by. Public so a reader of another actuator-keyed
    relation (a `tTheme` statement window) lands on the same voice the checker reads."""
    rows = conn.execute(
        "SELECT a.ID, AVG(n.midiNote) FROM tActuator a JOIN tNote n ON n.actuator = a.ID "
        "WHERE a.movement = :movement GROUP BY a.ID", {"movement": movement_id}).fetchall()
    assert rows, f"movement {movement_id}: no actuator carries a note."
    return {int(act): i
            for i, (act, _) in enumerate(sorted(rows, key=lambda r: -float(r[1])))}


_SIMULTANEITY_SQL = """
    SELECT n.actuator, n.onset_tick, COUNT(*) AS voices
    FROM tNote n
    JOIN tActuator a ON a.ID = n.actuator
    LEFT JOIN tNoteJunk j ON j.note = n.ID
    WHERE a.movement = :movement AND j.note IS NULL
    GROUP BY n.actuator, n.onset_tick HAVING COUNT(*) > 1
"""


def simultaneity_refusal(conn: sqlite3.Connection, movement_id: int) -> str:
    """Why this movement cannot enter the engine's note domain, or `''` if it can.

    A driver PARTITIONS a slice on this and says so, exactly as `barring` requires: quietly
    checking only the expressible movements would report a ceiling measured on a subset
    while reading as a ceiling on the family.
    """
    rows = conn.execute(_SIMULTANEITY_SQL, {"movement": movement_id}).fetchall()
    if not rows:
        return ""
    widest = max(int(r[2]) for r in rows)
    return (f"movement {movement_id}: {len(rows)} moments where one actuator sounds up to "
            f"{widest} notes at once. The engine's `Note.voice` is a monophonic line "
            f"(`_assert_voices_monophonic` asserts it); an actuator is a hand and may double-stop. "
            f"Neither splitting it into sub-voices (an invented voice surface -- refused "
            f"work) nor keeping the top note (a reduction, not the music) would measure "
            f"what R6 asks, so the movement is refused whole.")


def metre_refusal(metre: tuple[int, int]) -> str:
    """Why `check_piece` cannot take this metre, or `''`. It asserts the denominator, so a driver
    records a refusal instead of dying mid-slice; re-notating the bar would invent its beats. (One
    statement for every R6 driver: `tools/research/nvoice_checker_calibration.py` reads it here.)"""
    if metre[1] in PIECE_VALID_METRE_DENOMINATORS:
        return ""
    return (f"metre {metre[0]}/{metre[1]}: check_piece takes denominators "
            f"{sorted(PIECE_VALID_METRE_DENOMINATORS)} only; re-notating the bar would invent its "
            f"beats, so the movement is refused")


def movement_metre_refusal(conn: sqlite3.Connection, movement_id: int) -> str:
    """Why the checker cannot judge this movement's metre, or `''`: a metre change (`check_piece`
    takes one metre, and `movement_notes` asserts it) or a denominator it does not take
    (`metre_refusal`). A driver partitions on it beside `simultaneity_refusal`, for the same reason:
    one such movement would otherwise end the run for every other (BWV 858, 12/16, did)."""
    segments = movement_grid(conn, movement_id).metre.segments
    if len(segments) != 1:
        return (f"movement {movement_id}: the metre changes {len(segments) - 1} time(s), and "
                f"check_piece takes one metre for the whole piece")
    return metre_refusal((segments[0].num, segments[0].den))


def _assert_voices_monophonic(*, notes: list[Note], movement_id: int) -> None:
    """A `Note.voice` is a monophonic line: within one voice no two notes overlap. A
    double-stop (one actuator sounding two notes at once) breaks it and MUST be refused
    (`simultaneity_refusal`) before a movement is checked -- reaching here means a caller
    skipped that partition, and checking the overlap anyway reads the double-stop as
    spurious counterpoint faults. Fail loud instead. Durations are inter-onset intervals, so
    a monophonic line has `onset + duration == next onset` and never trips this; only a
    same-onset double-stop does. (#0235 restructured `movement_notes` off the deleted
    `_split_by_voice` guard; this restores it.)"""
    by_voice: dict[int, list[Note]] = {}
    for note in notes:
        by_voice.setdefault(note.voice, []).append(note)
    for vid, vnotes in by_voice.items():
        ordered = sorted(vnotes, key=lambda n: n.onset)
        for earlier, later in zip(ordered, ordered[1:]):
            assert earlier.onset + earlier.duration <= later.onset, (
                f"movement {movement_id}: voice {vid} has overlapping notes at onset "
                f"{later.onset} -- a Note.voice is a monophonic line, so a double-stop must "
                f"be refused (simultaneity_refusal) before the movement is checked.")


def movement_notes(conn: sqlite3.Connection,
                   movement_id: int) -> tuple[list[Note], tuple[int, int]]:
    """A real movement as the engine's own `Note` list, plus its metre.

    `degree` is 1 throughout and `local_key` is None: neither is a corpus fact, and the
    checks that read them (the chromatic warrant) are the ones this deliberately does not
    run. Stating that here is cheaper than a reader inferring a degree from the placeholder.

    ORNAMENTS ARRIVE ALREADY SIGNED (`analysis.io.canonical_stream`, finding #0235). The
    corpus writes a trill as twenty-one alternating semiquavers, and reading those as
    structural voice moves is what made real Bach's counterpoint report faults it does not
    commit: each step of the alternation was a parallel against the other voice's genuine
    motion, and the alternation itself was a literal loop. Collapsed, the trilling voice is
    OBLIQUE across its own span, which `is_parallel_perfect_pair` excludes outright
    (`da == 0 or db == 0`), so those faults do not survive -- by construction, not by luck.
    """
    grid: MovementGrid = movement_grid(conn, movement_id)
    voice = voice_of(conn, movement_id)
    assert len(grid.metre.segments) == 1, (
        f"movement {movement_id} changes metre {len(grid.metre.segments)} times, and "
        f"`check_piece` takes ONE metre for the whole piece -- its strong-beat and "
        f"crossing checks would read every bar after the first change against the wrong "
        f"grid. Check a single-metre movement, or give the checker a metre map.")
    segment = grid.metre.segments[0]
    metre: tuple[int, int] = (segment.num, segment.den)
    streams, _ = signed_streams(conn, movement_id, grid=grid, metre=metre)
    notes = [Note(pitch=n.pitch, onset=n.onset, duration=n.duration,
                  voice=voice[actuator], degree=1, ornament=n.ornament)
             for actuator, stream in streams.items() for n in stream]
    assert notes, f"movement {movement_id}: no notes to check."
    ordered = sorted(notes, key=lambda n: (n.onset, -n.pitch))
    _assert_voices_monophonic(notes=ordered, movement_id=movement_id)
    return ordered, metre


def collapse_refusals(conn: sqlite3.Connection, movement_id: int) -> tuple[str, ...]:
    """Every sub-floor group the ornament pass declined to name, or `()`.

    A driver prints these for the same reason it prints `simultaneity_refusal`: a run that
    reports a fault count while silently leaving part of the movement unspoken-for reads as
    a measurement of the whole.
    """
    grid: MovementGrid = movement_grid(conn, movement_id)
    segment = grid.metre.segments[0]
    return signed_streams(conn, movement_id, grid=grid,
                          metre=(segment.num, segment.den))[1]


# Fault kinds CALIBRATED ON GENERATED OUTPUT, reported here as warnings (#0236).
#
# `literal_repeat` was tuned against 18 collapsing generated preludes, and it does that job:
# all four committed reject fixtures flag and all four pass fixtures stay clean. Over the
# REPERTOIRE it names a property real Bach genuinely has -- BWV 999's bass holds one figure
# for five bars, and the gate flags that prelude four times, plus BWV 774 twice, BWV 783
# twice and BWV 998/2.
#
# It is not a rule that can be narrowed into agreement. Five structural discriminators were
# measured against the real-Bach flags AND the generated rejects together, and every one
# fails: the two populations show the same cell length in bars (generated 0.88), the same
# distinct-pitch counts, the same one-voice-locked texture, and the same travelling harmony
# underneath -- 3 of 4 distinct pitch-class sets per bar in BOTH. On every structural measure
# a collapsing tail and a held Bach figure are the same shape.
#
# So this is a SEVERITY question, not a detection one, and D012 already settles that kind: it
# downgrades leading-tone, dissonance and hidden-motion rules outside the context they were
# scoped for. `unprepared_dissonance` is downgraded on this rung for exactly that reason (see
# the module docstring). This is the same move for the same cause -- a gate reporting outside
# its calibration -- and it keeps the finding VISIBLE rather than silencing it.
_GENERATOR_CALIBRATED: frozenset[str] = frozenset({"literal_repeat"})


def check_movement(conn: sqlite3.Connection, movement_id: int) -> list[PieceFault]:
    """Every hard fault the engine's checker finds in a real movement.

    A fault whose gate was calibrated on GENERATED output is reported at warning severity
    (`_GENERATOR_CALIBRATED`): over the repertoire it describes the music rather than
    indicting it, and errors are meant to be the honest headline of this rung.
    """
    notes, metre = movement_notes(conn, movement_id)
    return [
        f if f.kind not in _GENERATOR_CALIBRATED else replace(f, severity="warning")
        for f in check_piece(notes=notes, metre=metre, voice_ranges=default_voice_ranges(notes), pairs=PAIR_DEFAULT)
    ]
