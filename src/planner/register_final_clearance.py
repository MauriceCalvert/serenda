"""Seat a final's grounded bass before bounding the soprano's approach."""

from cadence.cadence_template import CadenceTemplate
from planner import entry_planner

# The MIDI octave numbers a degree can be seated in (C-1 = 0 .. G9 = 127).
_MIDI_OCTAVES: int = 11


# How far above the TOP of the bass's band a FINAL soprano is floored: one semitone more than the
# widest leap a final's bass takes into its root (5-1 by a fifth, 7), so no soprano note can lie
# nearer a bass note than that leap -- the masked_resolution predicate's own condition
# (checker/piece_checker_proximity). Each hand's final-bar band is placed from its OWN compass
# (arc_planner.register_target), blind to the other hand: on the harpsichord they sit two octaves
# apart, on the clavichord (compass C2-C6, hands overlapping C3-E4) about fifteen semitones, and
# prelude_arch C/1002's final_ninth soprano sank to A3 G3 onto its bass's F3 G3, masking the bass's
# G3 -> C3. Floored, it seats A4 G4 E4 -- the harpsichord's own close. A compass the floor leaves
# too small for the formula keeps the minimum clearance required by its complete grounded bass.
_FINAL_SOPRANO_CLEARANCE: int = 8


def grounded_roots(*, degrees: tuple[int, ...], key: str, register: tuple[int, int]) -> list[int]:
    """Roots from which the whole bass formula still fits above its arrival."""
    low, high = register
    return sorted(root for octave in range(_MIDI_OCTAVES)
                  if low <= (root := entry_planner._degree_octave_midi(
                      degree=degrees[-1], octave=octave, key=key)) <= high
                  and entry_planner.register_fits(degrees=list(degrees), key=key, register=(root, high)))  # lawcheck: L029 computed root and instrument bound for clearance


def grounded_floor(*, degrees: tuple[int, ...], key: str, preferred: int,
                   compass: tuple[int, int]) -> int:
    """Keep the arc floor if it can hold a grounded cadence, else widen down to the nearest seat."""
    low, high = compass
    roots = grounded_roots(degrees=degrees, key=key, register=compass)
    assert roots, f"the final's bass formula {degrees} in {key} cannot ground within {low}-{high}"
    return min(preferred, roots[-1])


def _lowest_supported_soprano(*, degrees: tuple[int, ...], key: str, register: tuple[int, int],
                             bass_ceiling: int) -> int:
    """The least soprano pitch that leaves a complete bass seat below it."""
    roots = grounded_roots(degrees=degrees, key=key, register=(register[0], bass_ceiling))
    assert roots, (f"the final's bass formula {degrees} has no grounded root in {key} "
                   f"between the arc floor {register[0]} and instrument ceiling {bass_ceiling}")
    upper = min(high for high in range(roots[0] + 1, bass_ceiling + 1)
                if entry_planner.register_fits(degrees=list(degrees), key=key, register=(roots[0], high)))
    return upper + 1


def final_soprano_range(
    *, sop_range: tuple[int, int], bass_band: tuple[int, int], bass_ceiling: int,
    template: CadenceTemplate, key: str,
) -> tuple[tuple[int, int], int]:
    """Prefer clearance above the full bass band, and always leave space for its grounded formula."""
    minimum = max(sop_range[0], _lowest_supported_soprano(
        degrees=template.bass.degrees, key=key, register=bass_band, bass_ceiling=bass_ceiling))
    preferred = (max(minimum, bass_band[1] + _FINAL_SOPRANO_CLEARANCE), sop_range[1])
    degrees = list(template.soprano.degrees)
    if entry_planner.register_fits(degrees=degrees, key=key, register=preferred):
        return preferred, minimum
    feasible = (minimum, sop_range[1])
    assert entry_planner.register_fits(degrees=degrees, key=key, register=feasible), (
        f"the final soprano formula {degrees} in {key} cannot seat above its complete grounded bass: "
        f"soprano compass {sop_range}, bass register {bass_band}, minimum soprano pitch {minimum}")
    return feasible, minimum
