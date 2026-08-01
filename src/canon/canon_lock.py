"""The canon LOCK -- the fixed distance and interval the comes is derived by (A003).

A canon is STRICT imitation: voice 2 IS voice 1 shifted by a fixed temporal
distance and a fixed interval, for the whole piece. Those two numbers are the
genre's DATA (the `canon:` block of data/genres/canon.yaml), never a code
constant; this module is only their loader and their feasibility gate.

The gate is where the co-design lives (L021 -- fix feasibility at source, never
a degrading fallback). Two conditions make a strict canon possible at all, and a
brief that asks for anything else is REFUSED, never quietly relaxed:

  * the interval must be a whole number of OCTAVES. Any other interval moves the
    comes' pitch CLASSES, so the derived voice would sound pitches outside the
    slot's natural scale that no chromatic warrant (L007/L010) licenses -- a
    strict real canon at the fifth needs answer-mutation machinery that does not
    exist, and faking it with a tonal adjustment would stop the comes being
    mechanically derived, which is the whole point.
  * the distance must equal the harmonic GROUND's period. Then the chord under
    the comes at bar b is the chord the dux sang at bar b - distance -- the SAME
    chord -- so both voices are always spelling one harmony. That equality is
    what turns "not every subject admits a canon" from a wall into a search.
"""

from common.domain_canon import CanonLock

_OCTAVE_SEMITONES: int = 12


def lock_from_block(*, block: object, ground_len: int) -> CanonLock:
    """Validate a genre YAML `canon:` block against the ground it must lock to.

    External data is faulty until proven otherwise: shape, types and both
    co-design conditions are checked here, with a message that names the fix."""
    assert isinstance(block, dict), (
        f"a genre's `canon:` block must be a mapping with exactly "
        f"`distance_bars` and `interval_semitones`, got {block!r}"
    )
    assert set(block) == {"distance_bars", "interval_semitones"}, (
        f"a genre's `canon:` block takes exactly `distance_bars` and "
        f"`interval_semitones`, got keys {sorted(block)}"
    )
    distance: object = block["distance_bars"]
    interval: object = block["interval_semitones"]
    assert isinstance(distance, int) and not isinstance(distance, bool) and distance >= 1, (
        f"canon `distance_bars` must be a positive whole number of bars, got "
        f"{distance!r}"
    )
    assert isinstance(interval, int) and not isinstance(interval, bool), (
        f"canon `interval_semitones` must be a whole number of semitones, got "
        f"{interval!r}"
    )
    assert interval != 0 and interval % _OCTAVE_SEMITONES == 0, (
        f"canon `interval_semitones` must be a non-zero multiple of "
        f"{_OCTAVE_SEMITONES} (an octave canon), got {interval}. A canon at any "
        f"other interval transposes the comes' pitch classes out of the local "
        f"scale, so the derived voice sounds pitches the chromatic warrant "
        f"refuses. Fix: state an octave here, or build the real/tonal answer "
        f"mutation for the derived voice first -- do not relax the strictness."
    )
    assert distance == ground_len, (
        f"canon `distance_bars` is {distance} but the genre's `ground:` is "
        f"{ground_len} bars long. The canon distance MUST equal the ground's "
        f"period, or the comes replays its model over a different chord and no "
        f"subject admits a strict canon. Fix: set distance_bars to "
        f"{ground_len}, or author a {distance}-bar ground."
    )
    return CanonLock(distance_bars=distance, interval_semitones=interval)
