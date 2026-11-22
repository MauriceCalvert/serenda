"""Fit the finite cell vocabulary without reference to unrelated score notes."""
from fractions import Fraction

from analysis.grammar_audit.audit_cells import Cell, MAX_CELL_ATTACKS, MIN_CELL_ATTACKS, OCTAVE, SCALES, TRIADS
from analysis.grammar_audit.audit_types import Attack

_MAX_NEIGHBOUR = 2
_MAX_SCALE_STEP = 2


def _progression(pitches: tuple[int, ...], profiles: tuple[frozenset[int], ...],
                 direction: int) -> frozenset[int] | None:
    pcs = {pitch % OCTAVE for pitch in pitches}
    for profile in profiles:
        if pcs <= profile and all(
            (left + direction * jump) % OCTAVE not in profile
            for left, right in zip(pitches, pitches[1:]) for jump in range(1, abs(right - left))
        ):
            return profile
    return None


def _fit(window: tuple[Attack, ...], step: Fraction) -> Cell | None:
    pitches = tuple(attack.pitch for attack in window)
    origin, count = window[0], len(window)
    if len(set(pitches)) == 1:
        return Cell("pulse", origin, step, count)
    if 0 < abs(pitches[1] - pitches[0]) <= _MAX_NEIGHBOUR and pitches == (
        (pitches[0], pitches[1]) * ((count + 1) // 2)
    )[:count]:
        return Cell("alternating-neighbour", origin, step, count, neighbour=pitches[1])
    direction = 1 if pitches[-1] > pitches[0] else -1
    jumps = tuple(direction * (right - left) for left, right in zip(pitches, pitches[1:]))
    if min(jumps) <= 0 or max(jumps) >= OCTAVE:
        return None
    kind, profiles = ("scalar-run", SCALES) if max(jumps) <= _MAX_SCALE_STEP else ("triad-arpeggio", TRIADS)
    profile = _progression(pitches, profiles, direction)
    return Cell(kind, origin, step, count, direction, profile) if profile is not None else None


def fitted_at(attacks: tuple[Attack, ...], start: int) -> tuple[Cell, ...]:
    available = attacks[start:start + MAX_CELL_ATTACKS]
    if len(available) < MIN_CELL_ATTACKS:
        return ()
    step = available[1].at - available[0].at
    if step <= 0:
        return ()
    length = next((i for i, attack in enumerate(available)
                   if attack.at != available[0].at + i * step), len(available))
    return tuple(cell for size in range(MIN_CELL_ATTACKS, length + 1)
                 if (cell := _fit(available[:size], step)) is not None)
