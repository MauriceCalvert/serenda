"""Segment rendering entry: each segment's recipe names a bar program
(data/grammars/ritornello/bar_programs.yaml) mirroring its harmonic skeleton bar for
bar; the interpreter (bar_interpreter) walks it over the figure registry (A001).
Every figure samples the grid at its own onsets, so harmony and surface stay in
lockstep by construction.
"""

from dataclasses import replace

from common.domain import HarmonicGrid, Note
from grammar.bar_interpreter import run_program
from grammar.plan_types import Segment
from grammar.emit import frame_for
from theory.grid_harmony import slot_at


def render_segment(*, seg: Segment, grid: HarmonicGrid) -> list[Note]:
    notes: list[Note] = []
    run_program(notes, frame=frame_for(seg=seg, grid=grid))
    # The ritornello grammar chord-spells every pitch against the grid slot AT ITS OWN
    # ONSET (grammar.emit: the pitch is a member of that slot's chord, tonicisations and
    # all), so a note's spelling frame IS that slot's local key -- stamp it off the same
    # slot the emitter spelled against so the speller reads the frame off the note and
    # never re-derives it later (finding 0179; the frame the generator actually used).
    return [
        replace(n, local_key=slot_at(grid=grid, onset=n.onset).local_key)
        for n in notes
    ]
