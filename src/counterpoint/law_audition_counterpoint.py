"""Hard two-voice constraints for the strict offline subject sweep."""
from collections.abc import Sequence
from fractions import Fraction
from itertools import accumulate

from common.constants import SUBJECT_LEAP_RECOVERY_STEPS

from counterpoint.frame import VOICE_COUNTERSUBJECT
from counterpoint.melodic_types import Melodic
from counterpoint.model_grid import GridModel
from counterpoint.vertical import Verticals
from theory.metre import is_strong_beat_onset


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


def consonant_cells(*, cells: int, unit: Fraction, metre: tuple[int, int]) -> frozenset[int]:
    """The grid cells whose sonority must be consonant. A dissonance may sound only on a weak position, and only
    when the next strong beat resolves it, so the strong beats stay consonant (which is what resolves every weak
    dissonance before them) and so does the closing sonority, which resolves whatever weak dissonance precedes it
    when a metre gives its last bar no strong beat after the downbeat (2/2, 3/4)."""
    strong = {cell for cell in range(cells) if is_strong_beat_onset(cell * unit, metre)}
    return frozenset({*strong, cells - 1})


def add_audition_counterpoint(gm: GridModel, vertical: Verticals, melody: Melodic,
                             durations: Sequence[Fraction]) -> None:
    """Keep the strong beats (and the unresolved tail) consonant and require motion both ways."""
    keep = consonant_cells(cells=len(vertical.consonant), unit=gm.geom.unit, metre=gm.frame.metre)
    for cell in keep:
        gm.model.add(vertical.consonant[cell] == 1)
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
