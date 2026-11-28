# Duration convention: whole-note units (Fraction(1,4) = crotchet); onsets from the line's bar-1 downbeat

"""The METRIC GRID a library subject is laid on (subject_quality_first.md addendum A1, 2026-09-29).

Three rules, over the one beat and subdivision authority (`theory.metre_beats`: `subdivision_length`,
`is_beat_onset`, `beat_onsets_in_range`; #0476, A007 -- no private eighth, no second beat model):

- M1: a note of the SUBDIVISION value (an 8th in 4/4) or longer starts on the subdivision grid. A dotted value
  is judged by its undotted value, which is then itself the subdivision or longer (a dotted value under the
  subdivision is under it undotted too), so every value from the subdivision up starts on the subdivision grid
  -- exactly the rule the addendum's simulation measured (8th-or-longer on the 8th grid).
- M2: no note sounds across a bar line, so every downbeat after the first is struck.
- M3: never two CONSECUTIVE beats unstruck inside notes that began before them.

`admits(onset, value, metre)` is M1 + M2 for one note and has no memory; M3 needs the running covered-beat
state, which `MetricState` carries, so a laying check is `state.admits(value)` then `state.after(value)`.
`seats(values, metre)` is M1-M3 over a rhythm laid from the downbeat. A dotted 8th at 1/8, a 16th, then a
dotted 8th at 3/8 admits note by note and still leaves beats 2 and 3 unstruck: only the state sees it.
`MetricState.on_beat` is `is_beat_onset` at the running onset: the spin's own crotchets (a laid hold, a
crotchet lead) start on a beat.

LISTENER-NAMED BOUNDS (D018/E007), stricter than Bach by design, under the operator's delegation of his ear to
Bob (2026-09-21). M1, Bob: "onsets a sixteenth off the beat for a whole bar", "another broken chord limping a
sixteenth behind the beat"; Bach puts 2.0% of his 8th-or-longer notes a 16th off the 8th grid. M2, Bob: "the
downbeat of bar 2 simply never happens"; Bach holds 8.1% of interior downbeats over, all long tied notes. M3,
Bob: "two-bar lines that lose the beat"; Bach runs two displaced beats in 3.6% of subjects. Nothing is drawn
from these rules: they restrict a mined draw (spin_lay) and refuse a line (the library composer's falsifier).
The falsifiable half is tests/theory/metric_grid_test.py's must-reject fixtures; bound-versus-decision is the
review-gate. L028: every test is a Fraction divisibility or comparison of an onset by a grid (time by time).
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from functools import cache

from theory.metre import bar_length
from theory.metre_beats import beat_onsets_in_range, is_beat_onset, subdivision_length


@cache
def admits(*, onset: Fraction, value: Fraction, metre: tuple[int, int]) -> bool:
    """M1 + M2 for one note of *value* at *onset*: from the subdivision up it starts on the subdivision grid,
    and it ends at or before the next bar line."""
    assert value > 0 and onset >= 0, f"a note of {value} at {onset}: a value is positive, an onset not negative"
    grid: Fraction = subdivision_length(metre=metre)
    bar: Fraction = bar_length(metre=metre)
    return (value < grid or onset % grid == 0) and onset % bar + value <= bar


@cache
def _covered(*, onset: Fraction, value: Fraction, metre: tuple[int, int]) -> int:
    """How many beats sound INSIDE the note: after its onset and before its end, struck by nothing."""
    return sum(1 for beat in beat_onsets_in_range(start=onset, end=onset + value, metre=metre) if beat != onset)


@dataclass(frozen=True)
class MetricState:
    """The running laying state: the next note's onset, and whether the last beat BEFORE it sounded inside a
    note that began earlier (covered, M3). A line starts on the downbeat, nothing covered."""
    metre: tuple[int, int]
    onset: Fraction = Fraction(0)
    covered: bool = False

    @property
    def on_beat(self) -> bool:
        """Whether the next note starts on a beat (theory.metre_beats.is_beat_onset)."""
        return is_beat_onset(onset=self.onset, metre=self.metre)

    def admits(self, value: Fraction) -> bool:
        """M1-M3 for a note of *value* laid next: M1 and M2 (`admits`), and it leaves no two consecutive beats
        covered -- neither two inside it, nor one inside it right after a covered beat it does not strike."""
        return _state_admits(self, value)

    def after(self, value: Fraction) -> MetricState:
        """The state once a note of *value* sounds at the onset. Unchecked, so a head Bach wrote with a
        syncopation can be laid through; a laying check asks `admits` first."""
        inside: int = _covered(onset=self.onset, value=value, metre=self.metre)
        return MetricState(metre=self.metre, onset=self.onset + value,
                           covered=bool(inside) or (self.covered and not self.on_beat))


@cache
def _state_admits(state: MetricState, value: Fraction) -> bool:
    """`MetricState.admits`, remembered: the state is frozen and the answer depends on nothing else."""
    if not admits(onset=state.onset, value=value, metre=state.metre):
        return False
    inside: int = _covered(onset=state.onset, value=value, metre=state.metre)
    return inside < 2 and not (inside and state.covered and not state.on_beat)


def state_after(*, values: Sequence[Fraction], metre: tuple[int, int]) -> MetricState:
    """The running state after *values* are laid from the downbeat, unchecked (a head's own rhythm)."""
    state: MetricState = MetricState(metre=metre)
    for value in values:
        state = state.after(value)
    return state


def seats(*, values: Sequence[Fraction], metre: tuple[int, int]) -> bool:
    """M1-M3 over a rhythm laid from the downbeat: every note admitted at its running onset."""
    state: MetricState = MetricState(metre=metre)
    for value in values:
        if not state.admits(value):
            return False
        state = state.after(value)
    return True
