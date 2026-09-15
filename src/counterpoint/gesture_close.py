# Degree convention: 1-based (tonic=1, leading tone=7)
# Work is in GRID CELLS (window.unit each); a Note is (pitch_level, cells)

"""Kadenz -- the close (subject_gesture_first.md Zone 3, sg_engaging_subjects_solution.md 4.2 step 4).

The subject must ARRIVE, not stop mid-run: the last figure broadens onto chord tones and lands on a
chord tone of the frame's FINAL slot -- the tonic triad on a one-bar frame, the dominant triad where a
two-bar skeleton closes on V. The lead notes seat on the tonic-triad degrees {1,3,5}; the final note is
the largest value, its degree DRAWN uniformly among the caller's arrival degrees (D018). No corpus
share weights that draw: `subject_geometry.yaml`'s `final_degree` counts the last note of a whole-bar
extraction cut, not an arrival (operator ruling 2026-09-15: uniform). A single arrival degree is not a
draw and consumes no randomness, so the canon family, which passes the tonic alone because its coda is
appended, composes exactly what the unconditional tonic close it replaced composed.
`chord_tone_level` is shared with the decoration axis (a chord tone is where a figure seats).
Budget-exact in cells.
"""
import random

from counterpoint.gesture_spin import Note

_DEGREES: frozenset[int] = frozenset(range(1, 8))
# The longest LEAD note of the close -- a crotchet on the composer's 1/16 grid. The ARRIVAL value
# is no longer this: it is drawn per subject from the mined rhythm table and passed as
# `final_cells` (canon_breathing_solution.md Stage A1), because Bach's canonic voices arrive on a
# minim as readily as on a crotchet. The lead cap stays a crotchet: the notes BEFORE the arrival
# are the approach, and broadening them too would leave the Kadenz nothing to broaden into.
_MAX_LEAD_CELLS = 4


def _degree(pitch_level: int, start_degree: int) -> int:
    return ((start_degree - 1 + pitch_level) % 7) + 1  # lawcheck: L028 diatonic-degree wrap (an identity, not a clock)


def triad_degrees(root_degree: int) -> frozenset[int]:
    """The diatonic triad on *root_degree*: its root, third and fifth as 1-based degrees."""
    assert root_degree in _DEGREES, f"a triad root is a degree 1..7, got {root_degree}"
    return frozenset(_degree(step, root_degree) for step in (0, 2, 4))


TONIC_TRIAD: frozenset[int] = triad_degrees(1)
# The canon family's arrival: the tonic alone, because the canon appends its coda after the subject.
TONIC_ARRIVAL: frozenset[int] = frozenset({1})


def chord_tone_level(near: int, start_degree: int, *, degrees: frozenset[int] = TONIC_TRIAD) -> int:
    """The pitch level nearest *near* whose degree is in *degrees* (the tonic triad by default).
    Searches within a diatonic fourth either side; asserts one exists."""
    best: int | None = None
    for pitch_level in range(near - 4, near + 5):
        if _degree(pitch_level, start_degree) in degrees and (
                best is None or abs(pitch_level - near) < abs(best - near)):
            best = pitch_level
    assert best is not None, f"no degree of {sorted(degrees)} within a fourth of level {near}"
    return best


def _arrival_level(near: int, start_degree: int, arrival_degrees: frozenset[int],
                   rng: random.Random) -> int:
    """The final note's pitch level: its degree drawn uniformly among *arrival_degrees* (sorted, so the
    draw is a pure function of the rng), seated nearest the approach. One degree is no draw."""
    assert arrival_degrees and arrival_degrees <= _DEGREES, (
        f"arrival degrees must be a non-empty set of degrees 1..7, got {sorted(arrival_degrees)}; "
        f"pass the final slot's chord degrees (triad_degrees) or TONIC_ARRIVAL")
    choices: list[int] = sorted(arrival_degrees)
    degree: int = choices[0] if len(choices) == 1 else rng.choice(choices)
    return chord_tone_level(near, start_degree, degrees=frozenset({degree}))


def close(cur_pl: int, start_degree: int, budget_cells: int, final_cells: int, *,
          arrival_degrees: frozenset[int], rng: random.Random) -> list[Note]:
    """A broadened cadence filling exactly *budget_cells*: tonic-triad lead notes (<= a crotchet
    each), then the final note, *final_cells* long (the drawn arrival value), on a degree drawn from
    *arrival_degrees* -- the chord tones of the frame's final slot."""
    assert budget_cells >= 1, f"close budget {budget_cells} cells < 1"
    assert final_cells >= 1, (
        f"the close arrival is at least one cell, got {final_cells}; the value is DRAWN "
        f"(counterpoint.gesture_rhythm), so a zero means the draw or its table is wrong")
    final = min(final_cells, budget_cells)
    lead = budget_cells - final
    out: list[Note] = []
    cur = cur_pl
    while lead > 0:
        take = min(_MAX_LEAD_CELLS, lead)
        cur = chord_tone_level(cur, start_degree)
        out.append((cur, take))
        lead -= take
    out.append((_arrival_level(cur, start_degree, arrival_degrees, rng), final))
    return out
