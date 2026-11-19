"""Candidate written figures for the first automatic placement policy."""

from dataclasses import replace
from fractions import Fraction

from common.constants_cadence import ORNAMENT_MORDENT, ORNAMENT_TURN, ORNAMENT_UPPER_MORDENT
from common.domain import HarmonicGrid, Note
from common.domain_instrument import VoiceCapability
from output.ornament_realise import realise_ornaments, turn_neighbours
from planner.compound_ornaments import appoggiatura_with_mordent, prefixed_trill, slide_with_trill
from planner.written_ornaments import long_appoggiatura, springer, trill_with_termination
from theory.grid_harmony import slot_at

_SIXTEENTH = Fraction(1, 16)
_EIGHTH = Fraction(1, 8)
_QUARTER = Fraction(1, 4)
_GRID = Fraction(1, 64)
_THIRDS = frozenset({3, 4})
_DIATONIC_STEPS = frozenset({1, 2})


def keyboard_figures(
    host: Note, following: Note, grid: HarmonicGrid, *, ornate: bool,
) -> list[tuple[str, int, list[Note]]]:
    """Return the figure, budget cost and spelling for a contiguous melodic site."""
    slot = slot_at(grid, host.onset)
    if (host.ornament is not None or host.grip or host.duration not in (_EIGHTH, _QUARTER)
            or (host.onset / _GRID).denominator != 1 or host.onset + host.duration > slot.end):
        return []
    neighbours = turn_neighbours(host, slot)
    if neighbours is None:
        return []
    signs = {
        "lower mordent": ORNAMENT_MORDENT, "upper mordent": ORNAMENT_UPPER_MORDENT, "turn": ORNAMENT_TURN,
    }
    compact = [(name, 1, realise_ornaments(notes=[replace(host, ornament=sign)], grid=grid))
               for name, sign in signs.items()]
    if following.onset == host.onset + host.duration and abs(following.pitch - host.pitch) in _THIRDS:
        auxiliary = neighbours[0] if following.pitch > host.pitch else neighbours[1]
        if abs(following.pitch - auxiliary) in _DIATONIC_STEPS:
            compact.append(("Springer", 1, springer(host, grid, destination=following)))
    if not ornate or host.duration != _QUARTER:
        return compact
    return compact + [
        ("long upper appoggiatura", 2, long_appoggiatura(host, grid, from_below=False)),
        ("long lower appoggiatura", 2, long_appoggiatura(host, grid, from_below=True)),
        ("terminated trill", 2, trill_with_termination(host, grid)),
        ("prefixed trill", 2, prefixed_trill(host, grid, from_below=True)),
        ("appoggiatura with mordent", 2, appoggiatura_with_mordent(host, grid)),
        *([("slide with trill", 2, slide_with_trill(host, grid))] if not slot.raised_natural_pcs else []),
    ]


def placement_figures(
    host: Note, following: Note, grid: HarmonicGrid, capability: VoiceCapability, *, ornate: bool,
) -> list[tuple[str, int, list[Note], int]]:
    """Use the articulated figure families for which the actuator declares timing."""
    slot = slot_at(grid, host.onset)
    if (host.ornament is not None or host.grip or host.onset + host.duration > slot.end
            or (host.onset / _GRID).denominator != 1):
        return []
    neighbours = turn_neighbours(host, slot)
    if neighbours is None:
        return []
    turn_ms = capability.turn_min_attack_ms
    figures = [] if turn_ms is None else [
        (name, cost, attacks, turn_ms) for name, cost, attacks in keyboard_figures(host, following, grid, ornate=ornate)
    ]
    lean_ms = capability.appoggiatura_min_attack_ms
    if lean_ms is None or host.duration not in (_SIXTEENTH, _EIGHTH, _QUARTER):
        return figures
    upper, principal = long_appoggiatura(host, grid, from_below=False)
    short = min(_SIXTEENTH, host.duration / 2)
    compact = [replace(upper, duration=short), replace(principal, onset=host.onset + short,
                                                         duration=host.duration - short)]
    figures.append(("short upper appoggiatura", 1, compact, lean_ms))
    if ornate and host.duration == _QUARTER:
        figures.append(("long upper appoggiatura", 2, [upper, principal], lean_ms))
    return figures
