"""Segment rendering entry: each segment's recipe names a bar program
(data/ritornello/bar_programs.yaml) mirroring its harmonic skeleton bar for
bar; the interpreter (bar_interpreter) walks it over the verb registry (A001).
Every verb samples the grid at its own onsets, so harmony and surface stay in
lockstep by construction.
"""

from common.domain import HarmonicGrid, Note
from ritornello.bar_interpreter import run_program
from ritornello.plan_types import Segment
from ritornello.states import frame_for


def render_segment(*, seg: Segment, grid: HarmonicGrid) -> list[Note]:
    notes: list[Note] = []
    run_program(notes, frame=frame_for(seg=seg, grid=grid))
    return notes
