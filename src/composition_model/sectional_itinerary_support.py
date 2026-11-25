"""Phrase-level accompaniment rhythms for the sectional itinerary."""

from fractions import Fraction

from common.domain import HarmonicSlot
from common.domain_chordal import Line

_PULSES_PER_BAR = 8
_EXTENDED_CHORD = 4
# (attack, length, chord member, strike the grip), in eighth-note units.
_Pulse = tuple[int, int, int, bool]
_ARRIVAL: tuple[_Pulse, ...] = ((0, 5, 0, True),)
_PIVOT: tuple[_Pulse, ...] = ((0, 4, 0, True), (6, 2, -1, False))
_SWEEP: tuple[tuple[_Pulse, ...], ...] = (
    ((0, 3, 0, True), (5, 2, -1, False)),
    ((1, 3, 0, True), (6, 1, 1, False)),
    ((0, 2, 0, False), (3, 2, 1, False), (6, 2, -1, False)),
    ((0, 4, 0, True), (6, 2, -1, False)),
)
_CASCADE: tuple[tuple[_Pulse, ...], ...] = (
    ((0, 3, 0, True), (3, 2, 1, False), (6, 2, -1, False)),
    ((0, 2, 0, False), (2, 2, 1, False), (5, 1, -1, False), (7, 1, 1, False)),
    ((1, 2, 0, False), (4, 2, 0, True), (7, 1, 0, False)),
    ((0, 2, 0, True), (3, 1, -1, False), (5, 1, 1, False), (7, 1, -1, False)),
)
_RUNNING = {"sweep": _SWEEP, "cascade": _CASCADE}


def _answer(slot: HarmonicSlot, *, treble: Line) -> tuple[_Pulse, ...]:
    """Put the short chord in a written gap, or give a late interjection."""
    pulse = (slot.end - slot.start) / _PULSES_PER_BAR
    tail = slot.start
    gaps: list[tuple[Fraction, Fraction]] = []
    for onset, duration, _ in treble:
        if onset - tail >= pulse:
            gaps.append((tail, onset - tail))
        tail = onset + duration
    if slot.end - tail >= pulse:
        gaps.append((tail, slot.end - tail))
    if not gaps:
        return ((5, 2, 0, True),)
    onset, room = max(gaps, key=lambda gap: (gap[1], gap[0]))
    beat = int((onset - slot.start) / pulse)
    # Round a non-eighth onset UP to avoid landing before the gap starts.
    if slot.start + beat * pulse < onset:
        beat += 1
    end = int((onset + room - slot.start) / pulse)
    return ((beat, min(end - beat, 2), 0, True),) if end > beat else ((5, 2, 0, True),)


def _rhythm(slot: HarmonicSlot, *, texture: str, rank: int, bars: int, treble: Line) -> tuple[_Pulse, ...]:
    if len(slot.chord_pcs) >= _EXTENDED_CHORD:
        return _PIVOT
    if rank == 0 or rank == bars - 1:
        return _ARRIVAL
    if texture not in _RUNNING:
        return _answer(slot, treble=treble)
    menu = _RUNNING[texture]
    return menu[rank % len(menu)]  # lawcheck: L028 -- index the pattern within the phrase


def support(slot: HarmonicSlot, *, texture: str, bass: tuple[int, ...], rank: int, bars: int,
            treble: Line) -> tuple[Line, Line]:
    pulse = (slot.end - slot.start) / _PULSES_PER_BAR
    rhythm = _rhythm(slot, texture=texture, rank=rank, bars=bars, treble=treble)
    line: list[tuple[Fraction, Fraction, int]] = []
    grips: list[tuple[Fraction, Fraction, int]] = []
    for attack, length, member, chord in rhythm:
        onset, duration = slot.start + attack * pulse, length * pulse
        pitch = bass[member]
        line.append((onset, duration, pitch))
        if chord:
            grips.extend((onset, duration, p) for p in bass if p != pitch)
    return tuple(line), tuple(grips)
