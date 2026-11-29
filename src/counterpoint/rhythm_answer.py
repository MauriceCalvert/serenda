# Duration convention: whole-note units; the draw works in 16th CELLS.

"""An invertible countersubject's RHYTHM, drawn as a line that ANSWERS its subject (design
docs/Tier3_Design/countersubject/design_cs_character.md, 2026-10-04).

The operator, by ear: "if i play the 2nd voice solo, there's no melody, no rhythm". The old draw took each note's
value independently from a pooled note-value mix (`rhythm_draw.draw_closing_durations`), so a countersubject never
repeated a beat's rhythm: 0.00 of its beats recur against Bach's 0.50 in a first bar, and it changed value at 0.71
of its steps against his 0.22 (mined windows of his inventions, sinfonias and WTC fugues). This draw is the line
frames' own (`cs_build_rhythm.draw_rhythm`): per beat, the attack count from the mine's row for the SUBJECT's
attacks in that beat, the 16th pattern from the mine -- never the subject's own pattern where the mine offers
another (Bach's first bar: no lockstep beat) -- a beat of no attack holding the note before it, the close struck
with the subject's last note and held. The pitches are then solved over it exactly as before.
"""
import random
from fractions import Fraction

from counterpoint.cs_build_rhythm import CELL, draw_rhythm
from counterpoint.cs_build_table import figure_table_for, has_mined_beat
from counterpoint.duration_window import CS_NOTE_VALUE_SHARE, DurationWindow
from counterpoint.rhythm_draw import draw_closing_durations

# The mine records the crotchet beat and the dotted-crotchet beat (cs_build_table.has_mined_beat); a frame on another
# beat (an imported 3/8 or 2/2 subject, `subject_dcp_bridge`) keeps the pooled per-note draw it has always had -- the
# mine has nothing to say there.


def countersubject_durations(*, subject_durations: tuple[Fraction, ...] | list[Fraction], metre: tuple[int, int],
                             n_bars: int, budget: Fraction, window: DurationWindow, rng: random.Random,
                             avoid: tuple[Fraction, ...] = (), echo_cells: bool = False) -> list[Fraction]:
    """A solved countersubject's rhythm: on a mined beat the ANSWERING draw (module docstring), keeping clear of
    *avoid* (CS1's durations, for CS2) too. Other beats and finer onsets use the pooled note values in *window*,
    closing with the subject's last value."""
    on_mined_grid = all(not value % CELL for line in (subject_durations, avoid) for value in line)
    if not has_mined_beat(metre) or not on_mined_grid:
        return draw_closing_durations(rng=rng, budget=budget, window=window, note_value_share=CS_NOTE_VALUE_SHARE,
                                      close=subject_durations[-1])
    return answering_durations(subject_durations=subject_durations, metre=metre, n_bars=n_bars, rng=rng,
                               avoid=avoid, echo_cells=echo_cells)


def answering_durations(*, subject_durations: tuple[Fraction, ...] | list[Fraction], metre: tuple[int, int],
                        n_bars: int, rng: random.Random, avoid: tuple[Fraction, ...] = (), echo_cells: bool = False) -> list[Fraction]:
    """One countersubject rhythm over *n_bars* answering *subject_durations*: its durations, the last held to the
    end. *avoid* is another line's durations (CS1, for CS2) whose beat patterns the draw keeps clear of too."""
    table = figure_table_for(metre)
    beats = draw_rhythm(subject_durations=tuple(subject_durations), metre=metre, n_bars=n_bars,
                        table=table, rng=rng, echo_cells=echo_cells,
                        avoid=(tuple(subject_durations),) + ((tuple(avoid),) if avoid else ()))
    cells: list[int] = sorted(cell for beat in beats for cell in beat.onsets)
    end: int = table.beats_in(metre) * n_bars * table.beat_slots  # lawcheck: L028 beats x bars x slots -- a cell count
    assert cells and cells[0] == 0, f"the countersubject must strike the downbeat with its subject; drew {cells}"
    return [(b - a) * CELL for a, b in zip(cells, cells[1:] + [end])]
