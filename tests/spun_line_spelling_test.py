"""The speller facts fill 2 reads off a span's G surface (planner/spun_line_spelling.py; docs/Tier3_Design/
figure_memory.md A.0 R33b): X(s) per slot, and per note of the principal its previous and next notes' facts, the
runner part 0 above the line part 1, one 4/4 bar of quarters in A minor, i for the first half bar and V after it.

- X(i) holds F although i raises nothing: the runner's F4 at i's last onset steps into V's G#4, and the first pass
  raises it (pass 2). X(V) holds V's own raise, G.
- The facts read the span's own line only: the first note follows nothing, the last precedes nothing; G's G3 that the
  first pass raises is the previous note's `raised_next`, and the note after it follows a raisable note.
- Must-reject: a line sounding two notes at one onset is refused.
"""
from fractions import Fraction

import pytest

from common.domain import HarmonicGrid
from common.domain_line_plan import RawNote
from common.testing.dto_builders import a_grid, a_slot
from planner.line_kernel_types import Spelling
from planner.spun_line_spelling import span_spelling
from tests.line_kernel_test import Q
from tests.spun_line_solve_test import _spec

_HALF: Fraction = Fraction(1, 2)
_AM_I_V: HarmonicGrid = a_grid(slots=(
    a_slot(end=_HALF, local_key="Am", numeral="i", root_pc=9, chord_pcs=frozenset({9, 0, 4})),
    a_slot(start=_HALF, local_key="Am", function="D", numeral="V", root_pc=4, chord_pcs=frozenset({4, 8, 11}),
           raised_natural_pcs=frozenset({7}))))


def _notes(*pitches: int) -> tuple[RawNote, ...]:
    return tuple((i * Q, Q, p, 1) for i, p in enumerate(pitches))


def check_the_facts_read_the_first_pass_across_a_slot_change() -> None:
    # Runner E4 F4 | G4 A4 sounds E4 F#4 | G#4 A4; the line A3 B3 | G3 A3 raises its G3 (pass 1).
    facts = span_spelling(spec=_spec(1), part=1, sounded={0: {(1, 0): _notes(64, 65, 67, 69)},
                                                          1: {(1, 0): _notes(57, 59, 55, 57)}}, grid=_AM_I_V)
    assert facts == {
        0 * Q: Spelling(raised=frozenset({5}), follows_raisable=False, raised_next=None),
        1 * Q: Spelling(raised=frozenset({5}), follows_raisable=False, raised_next=55),
        2 * Q: Spelling(raised=frozenset({7}), follows_raisable=False, raised_next=None),
        3 * Q: Spelling(raised=frozenset({7}), follows_raisable=True, raised_next=None)}


def check_a_line_with_two_notes_at_one_onset_is_refused() -> None:
    """Must-reject: the facts are per onset, and a line sounds one note there."""
    line: tuple[RawNote, ...] = ((Fraction(0), Q, 57, 1), (Fraction(0), Q, 60, 1))
    with pytest.raises(AssertionError, match="two notes at one onset"):
        span_spelling(spec=_spec(1), part=1, sounded={0: {(1, 0): _notes(64)}, 1: {(1, 0): line}}, grid=_AM_I_V)
