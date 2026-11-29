"""tools/research/breath_census: the two plan facts it reads from a `.trace` -- the runner per bar (the texture's owner turns)
and the planned phrase breaths (the `L2br Breath b..` lines) -- in the flat trace and as tree nodes alike, and the
breath line it must refuse to guess at. Trace text written by hand in the formats `planner.phrase_breath_trace` and
the texture's turn lines print; E008: no past output is read.
"""
import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from breath_census import planned_of, runners_of  # noqa: E402

TREE = """\
\u251c\u2500 TEXTURE  runner_companions_2v  3 owner turns
\u2502  \u251c\u2500 turn b1-2  runner v0 (swap_turn) | v1 peer principal
\u2502  \u251c\u2500 turn b3-3  runner v1 (swap_turn) mark echo | v0 peer principal
\u2502  \u2514\u2500 turn b4-5  runner v0 (spin) | v1 peer principal
\u2502  \u251c\u2500 L2br Breath b4: plain at beat 4 (felt beat 2) of 6/8, 48.21 s, after 48.2 s of motion; \
kinds block_key+phrase; chord V in D; approach from b4 beat 1, span 3/8 (1.07 s), release 1/8 (0.36 s); \
lands A (lower) and C# (upper)
"""
FLAT = """\
L2p Texture turn b1-7  runner v0 (phase) | v1 peer principal
L2br Breath plan: q=84 felt beat 3/8 (1.07 s); after 30 s of motion ... | b32 33.2 s kinds phrase chord iii in Bb: \
plain -- breathes | stretches past 30 s: 0.0-33.2 s (+3.2 s)
L2br Breath b6: thinning at beat 2 (felt beat 2) of 3/4, 31.00 s, after 31.0 s of motion; kinds turn; chord I in C; \
approach from b5 beat 3, span 1/2 (2.03 s), release 1/8 (0.51 s); lands C (lower) and E (upper)
"""


def check_the_runner_per_bar_is_read_off_the_turns() -> None:
    assert runners_of(TREE) == {1: 0, 2: 0, 3: 1, 4: 0, 5: 0}
    assert runners_of(FLAT) == {bar: 0 for bar in range(1, 8)}


def check_a_trace_naming_no_turn_has_no_runner() -> None:
    assert runners_of("Faults: 0 error(s), 0 warning(s)\n") is None


def check_each_breath_lands_a_span_before_its_barline() -> None:
    assert planned_of(TREE, Fraction(3, 4)) == ((4, Fraction(3) - Fraction(3, 8), Fraction(3)),)
    assert planned_of(FLAT, Fraction(3, 4)) == ((6, Fraction(9, 2) - Fraction(1, 2), Fraction(9, 2)),)


def check_a_trace_with_no_breath_plans_none() -> None:
    assert planned_of("L2br Breath plan: q=84 ... | stretches past 30 s: none\n", Fraction(1)) == ()


def check_a_breath_line_the_census_cannot_read_is_refused() -> None:
    with pytest.raises(AssertionError, match="update `_BREATH`"):
        planned_of("L2br Breath b6: plain at beat 2, no span here\n", Fraction(1))
