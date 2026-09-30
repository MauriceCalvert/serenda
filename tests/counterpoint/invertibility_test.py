# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""The invertibility modes' own laws (counterpoint.invertibility), each on a pinned realised pair: the mode
refuses what its inversion would hear, and plain mode admits the same pair, so the refusal is the mode's.
Properties only (E008)."""

from fractions import Fraction

from counterpoint.frame import MODE_OCTAVE, MODE_PLAIN
from tests.counterpoint.support import build, cells_from_notes, feasible, make_frame, pin_realised

_S: Fraction = Fraction(1, 16)
_E: Fraction = Fraction(1, 8)
_Q: Fraction = Fraction(1, 4)
_RANGES: dict[int, tuple[int, int]] = {0: (60, 84), 1: (55, 79)}
# C major, 2/4: the subject G5 A5 G5 F5 E5 (a neighbour, then passing down) over the countersubject below.
_SUBJECT: tuple[list[Fraction], list[int]] = ([_S, _S, _S, _S, _Q], [79, 81, 79, 77, 76])
# E5 D5 C5: A5/E5 then G5/D5 -- two perfect fourths, both voices falling a step into the second.
_PARALLEL_FOURTHS: tuple[list[Fraction], list[int]] = ([_E, _E, _Q], [76, 74, 72])
# E5 held under the neighbour, then D5 C5: the same fourth A5/E5, left obliquely (G5/E5 a third).
_OBLIQUE_FOURTH: tuple[list[Fraction], list[int]] = ([_E + _S, _S, _Q], [76, 74, 72])


def _admits(mode: str, cs: tuple[list[Fraction], list[int]]) -> bool:
    gm = build(make_frame(metre=(2, 4), n_bars=1, ranges=_RANGES, invertibility=mode))
    for voice, (durations, midis) in enumerate((_SUBJECT, cs)):
        pin_realised(gm, voice, cells_from_notes(durations, midis, gm.geom.unit, gm.n_cells))
    return feasible(gm)


def check_octave_mode_refuses_parallel_fourths() -> None:
    """MUST-REJECT: parallel fourths invert at the octave to parallel fifths, so octave mode refuses them; plain
    mode admits the same pair (the refusal is the octave law's), and octave mode admits the same fourth left
    obliquely (the law is the parallel, not the fourth)."""
    assert _admits(MODE_PLAIN, _PARALLEL_FOURTHS), "plain mode refuses the fixture: the octave refusal would not bite"
    assert not _admits(MODE_OCTAVE, _PARALLEL_FOURTHS)
    assert _admits(MODE_OCTAVE, _OBLIQUE_FOURTH)
