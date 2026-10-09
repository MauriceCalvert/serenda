# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""A countersubject whose head clashes with the subject's enters AFTER it (weaver_key.clashing_heads; toccata
_implement.md S4p): a second or a seventh between the heads puts the head-rest breath first, in a middle entry
(``entry_breaths``) and in the exposition (``weaver_exposition._exp_breaths``, the clashing line's own part only).
REJECT half (E007): heads a third, fifth or sixth apart keep the plain entry first."""
from fractions import Fraction as F

from weave.weave_line import WeaveLine
from weave.weaver_exposition import _exp_breaths
from weave.weaver_key import clashing_heads, entry_breaths


def _line(degree: int, name: str) -> WeaveLine:
    return WeaveLine(degrees=(degree, degree), durations=(F(1, 4), F(1, 4)), pitch_levels=(0, 0), name=name)


def check_a_second_or_seventh_between_heads_clashes() -> None:
    lines = (_line(1, "S"), _line(3, "CS1"), _line(2, "CS2"))      # CS1 a third (clean), CS2 a second
    assert clashing_heads(lines) == frozenset({2})
    assert clashing_heads((_line(1, "S"), _line(7, "CS1"))) == frozenset({1}), "a seventh below clashes too"


def check_consonant_heads_do_not_clash() -> None:
    """REJECT: a third, a fifth, a sixth and the unison are not a clash."""
    for degree in (1, 3, 5, 6):
        assert clashing_heads((_line(1, "S"), _line(degree, "CS"))) == frozenset(), degree


def check_a_clash_puts_the_head_rest_first() -> None:
    plain = entry_breaths((0, 1, 2), 0)
    clash = entry_breaths((0, 1, 2), 0, heads_clash=True)
    assert plain[0] == {} and plain[1] == {1: (1, 0), 2: (1, 0)}
    assert clash[0] == {1: (1, 0), 2: (1, 0)} and clash[1] == {}


def check_the_exposition_rests_only_the_clashing_line_first() -> None:
    assert next(iter(_exp_breaths([3, 5], frozenset({2})))) == {5: (1, 0)}, "line 2 trails in trailing[1]"
    assert next(iter(_exp_breaths([3, 5]))) == {}
