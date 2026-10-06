# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Seat an imported MIDI line on the solver's grid and FRAME (the import path's step 2).

The solver reads a subject as a budget-exact attack pattern on the duration window's grid
(counterpoint.duration_window: unit 1/16), so an imported line must land on that grid and fill a
whole number of bars exactly. Each DURATION is the inter-onset interval -- a MIDI release is a
gate time, never notation (CLAUDE.md) -- and the last note is held to the frame's end.

The release is read for ONE thing: where the line ends, which fixes the frame's bar count. It is
never a duration, and no attempt is made to tell a short gate from a rest -- MIDI cannot
distinguish them, and guessing would be exactly the label-for-data mistake. The consequence is
stated rather than hidden: a REST written in the source reads as a longer preceding note. A
manifest row carries no per-note sounding length anyway (subject_dcp_provenance.emit_gesture
refuses one), so a resting subject could not be committed even if it were detected.
"""
from fractions import Fraction

from counterpoint.duration_window import default_window
from subject_generator.subject_import_read import ImportedLine
from theory.metre import bar_length


def frame_bars(*, line: ImportedLine, metre: tuple[int, int]) -> int:
    """The whole bars the line occupies: its last release rounded UP to the next bar. The
    default for the import tool's `--bars`, reported so the operator sees what was derived."""
    bar: Fraction = bar_length(metre=metre)
    bars: Fraction = line.releases[-1] / bar  # lawcheck: L028 elapsed time over bar length (time), a same-unit coordinate conversion
    return -((-bars.numerator) // bars.denominator)


def durations_on_grid(
    *, line: ImportedLine, metre: tuple[int, int], bars: int,
) -> tuple[Fraction, ...]:
    """The line's per-note inter-onset intervals over a *bars*-bar frame, every onset checked
    against the solver's grid; the last note is held to the frame's end. Refuses an anacrusis, an
    off-grid onset and a line sounding past the frame's end -- each names its own fix, and nothing
    is rounded into place."""
    unit: Fraction = default_window().unit
    span: Fraction = bar_length(metre=metre) * bars
    assert line.onsets[0] == 0, (
        f"the subject's first note attacks at {line.onsets[0]}, not at the start: an imported "
        f"subject fills its frame from the downbeat -- an anacrusis has no frame to sit in. A partite TUNE may "
        f"carry one: name its source with `tune:` in the brief instead (partite_genre.md S13)")
    assert line.releases[-1] <= span, (
        f"the subject sounds to {line.releases[-1]} but its {bars}-bar {metre[0]}/{metre[1]} frame "
        f"ends at {span}; pass --bars {frame_bars(line=line, metre=metre)} or shorten the line")
    for i, onset in enumerate(line.onsets):
        cells: Fraction = onset / unit  # lawcheck: L028 onset (time) over the grid unit (time), a same-unit coordinate conversion
        assert cells.denominator == 1, (
            f"note {i + 1} attacks at {onset}, off the solver's {unit} grid -- quantise the "
            f"subject to {unit} notes before exporting it")
    ends: tuple[Fraction, ...] = line.onsets[1:] + (span,)
    return tuple(end - onset for onset, end in zip(line.onsets, ends))
