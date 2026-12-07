"""The interior cadence's soprano FORMULA seat (moved out of `planner.cadence_planner_octaves` unchanged, M008, when
#528 bound it to the instrument's compass): the formula keeps its own shape from the departure the register plan's walk
gives it (that module's note on why the departure stands), moved by whole octaves only where its contour would carry
it out of the instrument.
"""

from counterpoint.stretto_tail import join_steps
from planner import entry_planner

# Every soprano formula in data/cadences/templates.yaml moves by step or third, so its contour is
# FIXED by its degrees: each move is the one representative in -3..+3
# (`counterpoint.stretto_tail.join_steps`), a contour decision and never an octave inferred from
# a pitch (L025). A fourth or fifth would be ambiguous -- which way the line leaps is a choice the
# data would have to state -- so a formula asking for one is refused at seat time.
_FORMULA_MAX_STEPS: int = 2


def _formula_contour(*, degrees: tuple[int, ...] | list[int], name: str) -> list[int]:
    """The soprano formula's pitch levels from its first note: each move the one diatonic
    representative in -3..+3 (`join_steps`), refused beyond a third (module note above)."""
    levels: list[int] = [0]
    for a, b in zip(degrees, degrees[1:]):
        step: int = join_steps(from_degree=a, to_degree=b)
        assert abs(step) <= _FORMULA_MAX_STEPS, (
            f"cadence template {name!r} moves its soprano {a} -> {b}, a leap of {abs(step) + 1} "
            f"degrees: a formula is seated as one line whose direction its degrees fix, and a "
            f"fourth or fifth does not say which way it goes. Add an explicit contour to the "
            f"template (and the loader) before a leaping soprano formula is used")
        levels.append(levels[-1] + step)
    return levels


def seat_formula(
    *, degrees: tuple[int, ...] | list[int], name: str, key: str, departure_octave: int,
) -> list[int]:
    """Per-note octaves for a cadence soprano FORMULA: its first note in *departure_octave*,
    every other note where the formula's own contour puts it (module note above). The seat is
    `entry_planner.pl_anchored_octaves` -- the one statement of the contour-to-octave arithmetic --
    pinned to the departure pitch itself, so the anchor is the caller's octave, not a guess."""
    departure: int = entry_planner._degree_octave_midi(
        degree=degrees[0], octave=departure_octave, key=key)
    octaves: list[int] = entry_planner.pl_anchored_octaves(
        degrees=list(degrees), pitch_levels=_formula_contour(degrees=degrees, name=name),
        key=key, register=(departure, departure), first_target=departure,  # lawcheck: L029 a degenerate band AT the caller's departure pitch, pinning the anchor -- no register is chosen here
    )
    assert octaves[0] == departure_octave, (
        f"cadence template {name!r}: the formula was seated from octave {octaves[0]}, not its "
        f"departure {departure_octave}")
    return octaves


# How many octaves either side of the walk's departure a formula may move to keep inside the instrument.
_COMPASS_OCTAVES: int = 2


def formula_in_compass(
    *, degrees: tuple[int, ...], name: str, key: str, departure_octave: int, compass: tuple[int, int],
) -> list[int]:
    """An interior formula seated from the walk's departure (`seat_formula`) -- or, where its own contour carries it out
    of the INSTRUMENT's compass from there, from the nearest octave of that departure that keeps it inside. The band
    keeps the walk's departure (module note); the compass is playability, a hard bound the formula may not leave (#528:
    essercizio Bm/16's interior PAC rose 1-3-5 from a B5 departure to F#6, over a harpsichord's F6)."""
    # Lazily, nearest octave first: the departure itself is seated and read before any other octave is tried (an
    # octave far from it may lie beyond the pitch range `seat_formula` can pin -- Q1's fugue Gm/1303, octave 8).
    shifts: list[int] = sorted(range(-_COMPASS_OCTAVES, _COMPASS_OCTAVES + 1), key=lambda s: (abs(s), s))
    seats = (seat_formula(degrees=degrees, name=name, key=key, departure_octave=departure_octave + s) for s in shifts)
    inside: list[int] | None = next((
        octaves for octaves in seats
        if all(compass[0] <= entry_planner._degree_octave_midi(degree=d, octave=o, key=key) <= compass[1]
               for d, o in zip(degrees, octaves))), None)
    assert inside is not None, (
        f"cadence template {name!r} in {key}: no octave within {_COMPASS_OCTAVES} of the departure octave "
        f"{departure_octave} seats its soprano formula inside the instrument's compass {compass} -- the formula spans "
        f"more than the instrument, a template/scoring fault")
    return inside
