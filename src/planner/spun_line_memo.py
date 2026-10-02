"""The class MEMO of the second-voice solve (stage M1w, the design C3's S4; figure_memory.md S4.2): a metric-class
member arrives on note i from a grid point one beat or one subdivision before the point it holds, and the earlier
note sounding there may be ANY earlier note of the span, not only the previous one. The solve's state carries each
such REFERENCED note's position while a later onset still reads it.

**Exact compression**: a referenced note's position is stored only if its pitch forms a perfect class (unison or
octave, fifth) with SOME runner note it is read against; otherwise `NO_MEMBER`, because `is_metric_parallel_pair`
needs a perfect class at the first point. Two states that differ only in pitches that can start no member are the
same state.

**The seam memo is the same mechanism**: at a known successor (C3 S3) the referenced notes are this span's notes
sounding one beat and one subdivision before the seam, and the second point is the successor's first note.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from fractions import Fraction

from checker.piece_checker_beat_octaves import is_beat_octave_pair, is_metric_parallel_pair
from common.constants import PIECE_PERFECT_SEMITONE_CLASSES
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from planner.spun_line_facts import SpanFacts
from planner.spun_line_runner import RunnerLine
from realizer.spun_request import SpunOnset

# A referenced note whose pitch can start no member.
NO_MEMBER: None = None
# The memo: (note index, stored position, or NO_MEMBER) for every referenced note still read.
Memo = tuple[tuple[int, int | None], ...]


def stored(*, facts: SpanFacts, midi: Mapping[int, int], i: int, pos: int) -> int | None:
    """The memo's value for note *i* at *pos* (module docstring: the exact compression)."""
    against: tuple[int, ...] = facts.refs[i][1]
    return pos if any(abs(midi[pos] - r) % PIECE_OCTAVE_SEMITONES in PIECE_PERFECT_SEMITONE_CLASSES  # lawcheck: L028 interval class
                      for r in against) else NO_MEMBER


def advance(*, facts: SpanFacts, midi: Mapping[int, int], memo: Memo, i: int, pos: int) -> Memo:
    """The memo after note *i* sounds *pos*: notes no later onset reads are dropped, *i* added if one does."""
    kept: Memo = tuple((j, v) for j, v in memo if facts.refs[j][0] > i)
    if i in facts.refs and facts.refs[i][0] > i:
        return (*kept, (i, stored(facts=facts, midi=midi, i=i, pos=pos)))
    return kept


def class_member(*, a1: int, b1: int, a2: int, b2: int, on_beat: bool) -> bool:
    """The solve's CLASS between two grid verticals: the metric class (`is_metric_parallel_pair`), and on the BEAT grid
    also W4's beat octaves (`is_beat_octave_pair`: oblique motion included) -- D012's solvers price `beat_octaves`
    (C3 S17: prelude 14 b3's oblique E5/E3 -> E4/E3 at a swap). Both need a perfect class at the first point, so the
    memo's compression stays exact."""
    return is_metric_parallel_pair(a1=a1, b1=b1, a2=a2, b2=b2) or (
        on_beat and is_beat_octave_pair(a1=a1, b1=b1, a2=a2, b2=b2))


def far_member(*, facts: SpanFacts, midis: Sequence[Mapping[int, int]], memo: Memo, i: int, pos: int) -> bool:
    """Whether note *i* at *pos* completes a metric-class member from a grid point an earlier note holds."""
    if not facts.far[i]:
        return False
    held: dict[int, int | None] = dict(memo)
    here: int = midis[i][pos]
    return any(held[j] is not NO_MEMBER and class_member(a1=midis[j][held[j]], b1=r1, a2=here, b2=r2, on_beat=beat)
               for j, r1, r2, beat in facts.far[i])


def seam_grid(*, onsets: Sequence[SpunOnset], hear: RunnerLine, run: RunnerLine, seam: Fraction,
              steps: Sequence[Fraction]) -> tuple[tuple[int, int, bool], ...]:
    """The seam memo's referenced notes: for each step the seam lies on, the note of this span sounding one step
    before the seam and the runner as it sounds there, as (note index, runner pitch, on the beat grid)."""
    out: list[tuple[int, int, bool]] = []
    for step in steps:
        g: Fraction = seam - step
        j: int | None = next((k for k in range(len(onsets) - 1, -1, -1) if onsets[k].onset <= g < onsets[k].end), None)
        if seam % step == 0 and j is not None and run.at(g) is not None:
            out.append((j, hear.at(g), step == steps[0]))
    return tuple(out)
