# Degree convention: 1-based (tonic=1, leading tone=7)
# Work is in GRID CELLS (window.unit each); a Note is (pitch_level, cells)

"""Kadenz -- the close (subject_gesture_first.md Zone 3, sg_engaging_subjects_solution.md 4.2 step 4).

The subject must ARRIVE, not stop mid-run: the last figure broadens onto chord tones and lands on
the tonic. Chord tones are the tonic-slot triad degrees {1,3,5}; the final note is degree 1 and the
largest value. `chord_tone_level` is shared with the decoration axis (a chord tone is where a figure
seats). Budget-exact in cells.
"""
from counterpoint.gesture_spin import Note

_CHORD_DEGREES = frozenset({1, 3, 5})
_MAX_CLOSE_CELLS = 4   # a crotchet -- the broadened arrival value


def _degree(pitch_level: int, start_degree: int) -> int:
    return ((start_degree - 1 + pitch_level) % 7) + 1  # lawcheck: L028 diatonic-degree wrap (an identity, not a clock)


def chord_tone_level(near: int, start_degree: int, *, tonic: bool = False) -> int:
    """The pitch level nearest *near* whose degree is a tonic-triad chord tone (the tonic if
    *tonic*). Searches within a diatonic fourth either side; asserts one exists."""
    wanted = {1} if tonic else _CHORD_DEGREES
    best: int | None = None
    for pitch_level in range(near - 4, near + 5):
        if _degree(pitch_level, start_degree) in wanted:
            if best is None or abs(pitch_level - near) < abs(best - near):
                best = pitch_level
    assert best is not None, f"no chord tone within a fourth of level {near}"
    return best


def close(cur_pl: int, start_degree: int, budget_cells: int) -> list[Note]:
    """A broadened cadence filling exactly *budget_cells*: chord-tone lead notes (<= a crotchet
    each), the final note the tonic and the largest value (the arrival)."""
    assert budget_cells >= 1, f"close budget {budget_cells} cells < 1"
    final = min(_MAX_CLOSE_CELLS, budget_cells)
    lead = budget_cells - final
    out: list[Note] = []
    cur = cur_pl
    while lead > 0:
        take = min(_MAX_CLOSE_CELLS, lead)
        cur = chord_tone_level(cur, start_degree)
        out.append((cur, take))
        lead -= take
    out.append((chord_tone_level(cur, start_degree, tonic=True), final))
    return out
