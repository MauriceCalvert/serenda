"""Hard two-voice constraints for the strict offline subject sweep."""
from collections.abc import Sequence
from fractions import Fraction
from itertools import accumulate

from common.constants import SUBJECT_LEAP_RECOVERY_STEPS

from counterpoint.frame import VOICE_COUNTERSUBJECT
from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals


def varied_rhythm(durations: Sequence[Fraction | str]) -> bool:
    """A change of value before the shared closing hold."""
    return len({Fraction(value) for value in durations[:-1]}) > 1


def changes_direction(levels: Sequence[int]) -> bool:
    motion = {int(b > a) - int(b < a) for a, b in zip(levels, levels[1:])}
    return {-1, 1} <= motion


def recovers_leaps(levels: Sequence[int]) -> bool:
    moves = [b - a for a, b in zip(levels, levels[1:])]
    return all(abs(leap) < SUBJECT_LEAP_RECOVERY_STEPS or abs(step) == 1 and leap * step < 0
               for leap, step in zip(moves, moves[1:] + [0]))


def add_audition_counterpoint(gm: GridModel, vertical: Verticals, melody: Melodic,
                             durations: Sequence[Fraction]) -> None:
    """Keep every simultaneous interval consonant and require motion both ways."""
    for consonant in vertical.consonant:
        gm.model.add(consonant == 1)
    rises = sum(melody.up[VOICE_COUNTERSUBJECT])
    changes = sum(melody.moved[VOICE_COUNTERSUBJECT])
    gm.model.add(rises > 0)
    gm.model.add(changes > rises)
    cells = [int(onset / gm.geom.unit) for onset in accumulate(durations[:-1], initial=Fraction(0))]
    _add_leap_recovery(gm, melody, cells)


def _add_leap_recovery(gm: GridModel, melody: Melodic, cells: list[int]) -> None:
    voice = VOICE_COUNTERSUBJECT
    levels = gm.pos[voice]
    for before, after, recovery in zip(cells, cells[1:], cells[2:] + [None]):
        motion = levels[after] - levels[before]
        if recovery is None:
            gm.model.add(motion < SUBJECT_LEAP_RECOVERY_STEPS)
            gm.model.add(-motion < SUBJECT_LEAP_RECOVERY_STEPS)
            continue
        for direction in (-1, 1):
            leap = gm.model.new_bool_var(f"audition_leap_{after}_{direction}")
            gm.model.add(direction * motion >= SUBJECT_LEAP_RECOVERY_STEPS).only_enforce_if(leap)
            gm.model.add(direction * motion < SUBJECT_LEAP_RECOVERY_STEPS).only_enforce_if(leap.negated())
            gm.model.add(direction * (levels[recovery] - levels[after]) == -1).only_enforce_if(leap)
            gm.model.add_implication(leap, melody.step_into[voice][recovery])
