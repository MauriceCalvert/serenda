# Duration convention: whole-note units.

"""The canon rhythm mine's corpus READER (spec S0.3).

Reads `vMovement` + `vNoteStrict` into the plain per-voice measurements
`analysis.device.extract_canon_rhythm.voice_rhythm` consumes. Three facts govern it:

  * `Duration` in the corpus is the INTER-ONSET interval, so it can never show a rest; the sounding
    length comes from `release_tick - onset_tick` over the movement's own `ppq` (CLAUDE.md).
  * `tActuator.ordinal` is MIDI order, not register, so which actuator is the free BASS is
    ASSERTED by register (its median pitch below both canonic voices), never assumed.
  * An actuator may attack two notes at once (a double stop); the voice's RHYTHM is its attack
    instants, so simultaneous notes collapse to one attack that sounds until the last releases.

A movement whose metre is absent or changes mid-piece is EXCLUDED and counted -- its bar length is
not one number, and the 2-bar window is measured in bars. Excluding and saying so is the census
`mine_peer_rhythm` keeps; nothing is substituted for it.
"""

import sqlite3
from fractions import Fraction

from analysis.device.canon_rhythm_types import VoiceRhythm
from analysis.device.extract_canon_rhythm import voice_rhythm

_TICK_DENOM: int = 4          # ppq is ticks per QUARTER; a whole note is four of them
_OFFSET_GRID: int = 64        # the finest notated position the quantised Offset carries
_PAIR_ORDINALS: tuple[int, int] = (1, 2)
_BASS_ORDINAL: int = 3


def _median(values: list[int]) -> float:
    ordered: list[int] = sorted(values)
    return ordered[len(ordered) // 2]


def canonic_voices(conn: sqlite3.Connection, movement_id: int) -> tuple[int, int, int | None]:
    """`(pair a, pair b, bass or None)` as actuator ORDINALS, the bass asserted by register."""
    pitches: dict[int, list[int]] = {}
    for ordinal, midi in conn.execute(
            "SELECT actuator_ordinal, midiNote FROM vNoteStrict "
            "WHERE movement = ? AND junk_reason IS NULL", (movement_id,)):
        pitches.setdefault(int(ordinal), []).append(int(midi))
    assert set(_PAIR_ORDINALS) <= set(pitches), (
        f"movement {movement_id} sounds actuator ordinals {sorted(pitches)}; a canon's pair is "
        f"ordinals {list(_PAIR_ORDINALS)} -- fix the population query, not this reader")
    if _BASS_ORDINAL not in pitches:
        return (*_PAIR_ORDINALS, None)
    bass: float = _median(pitches[_BASS_ORDINAL])
    assert all(bass < _median(pitches[o]) for o in _PAIR_ORDINALS), (
        f"movement {movement_id}: actuator ordinal {_BASS_ORDINAL} (median MIDI {bass}) is not "
        f"below both canonic voices ({[_median(pitches[o]) for o in _PAIR_ORDINALS]}), so it is "
        f"not the free bass. Ordinal is MIDI order, not register -- exclude this movement from "
        f"the population, or correct the source file's track order")
    return (*_PAIR_ORDINALS, _BASS_ORDINAL)


def _attacks(
    conn: sqlite3.Connection, movement_id: int, ordinal: int, ppq: int,
) -> tuple[tuple[Fraction, ...], tuple[Fraction, ...]]:
    """One actuator's `(onsets, sounding lengths)`: simultaneous notes collapse to one attack
    sounding until the last of them releases."""
    held: dict[Fraction, Fraction] = {}
    for offset, onset_tick, release_tick in conn.execute(
            "SELECT Offset, onset_tick, release_tick FROM vNoteStrict WHERE movement = ? "
            "AND actuator_ordinal = ? AND junk_reason IS NULL ORDER BY onset_tick",
            (movement_id, ordinal)):
        at: Fraction = Fraction(str(offset)).limit_denominator(_OFFSET_GRID)
        sounding: Fraction = Fraction(int(release_tick) - int(onset_tick), ppq * _TICK_DENOM)
        held[at] = max(held.get(at, sounding), sounding)
    ordered: list[Fraction] = sorted(held)
    return tuple(ordered), tuple(held[t] for t in ordered)


def mine_slice_canon_rhythm(
    conn: sqlite3.Connection, movements: list[int],
) -> tuple[list[VoiceRhythm], dict[int, str]]:
    """Every canon voice of `movements` measured, plus the census of what was EXCLUDED and why."""
    out: list[VoiceRhythm] = []
    excluded: dict[int, str] = {}
    for mid in movements:
        ppq, num, den = conn.execute(
            "SELECT ppq, time_num, time_den FROM vMovement WHERE ID = ?", (mid,)).fetchone()
        changes: int = conn.execute(
            "SELECT COUNT(*) FROM tMovementMetre WHERE movement = ?", (mid,)).fetchone()[0]
        if num is None or den is None or changes:
            excluded[mid] = "metre changes" if changes else "no metre"
            continue
        pair_a, pair_b, bass = canonic_voices(conn, mid)
        for ordinal, role in ((pair_a, "canonic"), (pair_b, "canonic"), (bass, "bass")):
            if ordinal is None:
                continue
            onsets, soundings = _attacks(conn, mid, ordinal, int(ppq))
            out.append(voice_rhythm(
                movement=mid, ordinal=ordinal, role=role, metre=(int(num), int(den)),
                bar=Fraction(int(num), int(den)), onsets=onsets, soundings=soundings))
    return out, excluded
