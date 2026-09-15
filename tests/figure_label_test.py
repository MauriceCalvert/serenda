"""The trace's per-bar figure label reads the REALISED cell (prelude break plan A1): the head is
F.subject, its diminution / augmentation the climax wave / closing ritard on that figure, and any
other cell the COMPANION -- never F.subject where the notes play the second figure.
"""
from fractions import Fraction

from common.domain_subject import GestureCell
from device_schedule.device_schedule_figure_schedule import (
    FIGURE_COMPANION_LABEL, FIGURE_SUBJECT, FIGURE_SUBJECT_AUGMENTED, FIGURE_SUBJECT_DIMINISHED,
    cell_figure_label,
)
from planner.cell_transforms import augment_cell, diminish_cell

# An eighth-note head: it can be both diminished (to sixteenths, the grid floor) and augmented.
_HEAD = GestureCell(intervals=(2, -1, 2), durations=(Fraction(1, 8),) * 4)
_OTHER = GestureCell(intervals=(1, 1, -2, 1), durations=(Fraction(1, 16),) * 5)


def check_head_and_its_transforms_are_the_subject() -> None:
    assert cell_figure_label(cell=_HEAD, head=_HEAD) == FIGURE_SUBJECT
    assert cell_figure_label(cell=diminish_cell(cell=_HEAD), head=_HEAD) == FIGURE_SUBJECT_DIMINISHED
    assert cell_figure_label(cell=augment_cell(cell=_HEAD), head=_HEAD) == FIGURE_SUBJECT_AUGMENTED


def check_any_other_cell_is_the_companion() -> None:
    assert cell_figure_label(cell=_OTHER, head=_HEAD) == FIGURE_COMPANION_LABEL
    assert cell_figure_label(cell=_OTHER, head=_HEAD) != FIGURE_SUBJECT
