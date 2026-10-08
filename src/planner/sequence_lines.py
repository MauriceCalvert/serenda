"""The LINES of one sequence link (docs/Tier3_Design/toccata.md S6q.2): the model's attacks as notes in the link's
key, each sounding the witness's own value (Bach's quarter then a rest at the figure's head, the quarters his lines
end on: a held half there put the top's 16th on the alto's key, the second compose's unisons); and the figure's JOIN,
two 32nds turning into the next link's first figure note: the note itself, then the semitone below it (910/2, 11 of
its 19 joins; the semitone resolves up into the next bar, so the checker's figural warrant covers it where it is
chromatic to the link). The join is written once the links are seated (`sequence_plan`), between two links whose
figure lies in the SAME part: at a layout seam the figure changes hands and the link ends as the last link does,
its figure's last attack at its value.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain_chordal import Line
from common.domain_sequence import SequenceLine, SequenceModel
from planner.sequence_pitch import pitch

Attacks = list[tuple[Fraction, list[int]]]      # (onset inside the bar, the pitches struck)
_JOIN: tuple[Fraction, Fraction] = (Fraction(1, 16), Fraction(1, 32))   # the join's two 32nds before the bar's end
_SEMITONE: int = 1


def attacks(line: SequenceLine, *, key: str, shift: int) -> Attacks:
    """The line's attacks as pitches in *key*, the section's register *shift* applied."""
    return [(o, [pitch(n, key=key) + shift for n in stack]) for o, stack in zip(line.onsets, line.stacks)]


def link_line(*, model: SequenceModel, index: int, key: str, shift: int, start: Fraction) -> Line:
    """Line *index* of *model* over the link starting at *start*, each attack at its witness value (module docstring)."""
    at: Attacks = attacks(model.lines[index], key=key, shift=shift)
    return tuple((start + onset, value, p) for (onset, pitches), value in zip(at, model.lines[index].values)
                 for p in pitches)


def joined(line: Line, *, next_first: int, end: Fraction) -> Line:
    """*line* (a figure's, ending at the bar *end*) with its join into *next_first* (module docstring): the last
    attack cut to the join's onset where it runs into it, then the two 32nds."""
    at: Fraction = end - _JOIN[0]
    cut = tuple((o, min(d, at - o), m) for o, d, m in line)
    assert all(d > 0 for _o, d, _m in cut), f"a figure's attack starts inside its join at {at}"
    return cut + ((at, _JOIN[0] - _JOIN[1], next_first), (end - _JOIN[1], _JOIN[1], next_first - _SEMITONE))
