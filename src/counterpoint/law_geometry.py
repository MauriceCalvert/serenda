"""range and physical_leap as hard constraints (design S4).

`range` (`_check_ranges`) is enforced BY CONSTRUCTION: each voice's `midi` variable
domain is its concert-MIDI compass [lo, hi] and the spelling table is filtered to it
(model_grid), so no realised note can fall outside its register. Nothing to add here.

`physical_leap` (`_check_physical_leaps`): consecutive notes of a voice differ by at
most the actuator's physical `max_leap` (semitones, not diatonic). On the grid the
note-to-note leap is the midi change at an attack; a sustain has change 0, so bounding
`|midi[c] - midi[c-1]| <= max_leap` for every cell reproduces the note-ordered detector.
"""

from ortools.sat.python import cp_model

from counterpoint.model_grid import GridModel


def add_physical_leap(gm: GridModel) -> None:
    """Bound every voice's cell-to-cell midi change by its physical max_leap."""
    m: cp_model.CpModel = gm.model
    for v in range(gm.n_voices):
        leap: int = gm.frame.voice_max_leap[v]
        for c in range(1, gm.n_cells):
            m.add(gm.midi[v][c] - gm.midi[v][c - 1] <= leap)
            m.add(gm.midi[v][c - 1] - gm.midi[v][c] <= leap)
