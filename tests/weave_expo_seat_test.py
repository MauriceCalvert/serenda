# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The exposition step seated JOINTLY (weave.weave_expo_seat; toccata_implement.md S4j): the four-voice fugue's
step takes, among each line's two octaves nearest its home, the combination with the fewest crossing and unison
moments, then home_seat's own order -- so it never clashes more than the line-by-line seat, and where that seat is
clean it is the same seat. REJECT halves (E007): a line with no in-compass octave is refused; a step with a part off
the home path is not seated jointly."""
from dataclasses import replace
from fractions import Fraction as F

import pytest

from weave.weave_complex import WeaveComplex, example_a
from weave.weave_expo_seat import clashes, home_octaves, joint_applies, joint_seats
from weave.weave_parts import WeaveParts
from weave.weave_place import home_seat, realized_midis

_FOUR: WeaveParts = WeaveParts(order=(0, 1, 2, 3), first=0, foundation=3)
_WIDE: dict[int, tuple[int, int]] = {0: (53, 89), 1: (29, 89), 2: (29, 89), 3: (29, 65)}


def _cx(centres: dict[int, int]) -> WeaveComplex:
    return replace(example_a(), parts=_FOUR, compass=_WIDE, bands=_WIDE, centres=centres,
                   apex=dict.fromkeys(range(4), 84), home_apex={v: c + 7 for v, c in centres.items()})


def _placed(cx: WeaveComplex, pairs, octaves: dict[int, int]) -> dict:
    out = {}
    for line, voice in pairs:
        at, notes = F(0), []
        for d, m in zip(line.durations, realized_midis(line, cx.key, octaves[voice], 0)):
            notes.append((at, d, m))
            at += d
        out[voice] = tuple(notes)
    return out


def check_clashes_count_crossed_and_unison_moments() -> None:
    placed = {0: ((F(0), F(1, 2), 60), (F(1, 2), F(1, 2), 72)), 1: ((F(0), F(1), 64),)}
    assert clashes(placed, (0, 1)) == (1, 0), "part 0 under part 1 at the first onset"
    assert clashes({0: ((F(0), F(1), 64),), 1: ((F(0), F(1), 64),)}, (0, 1)) == (0, 1)


def check_the_joint_seat_never_clashes_more_and_keeps_a_clean_seat() -> None:
    lines = example_a().lines
    for centres in ({0: 71, 1: 65, 2: 59, 3: 52}, {0: 73, 1: 67, 2: 58, 3: 51}, {0: 70, 1: 64, 2: 60, 3: 50}):
        cx = _cx(centres)
        for voices in ((1, 0), (2, 1, 0), (3, 2, 1)):
            pairs = list(zip(lines, voices))
            alone = {v: home_seat(line=ln, key=cx.key, level=0, compass=cx.compass[v], centre=cx.centres[v],
                                  prev=None) for ln, v in pairs}
            joint = joint_seats(cx=cx, lines=pairs, level=0, last={})
            near = {v: [o for o, _m in home_octaves(line=ln, key=cx.key, level=0, compass=cx.compass[v],
                                                    centre=cx.centres[v])[:2]] for ln, v in pairs}
            assert all(joint[v] in near[v] for v in joint), "each line one of its two octaves nearest home"
            assert clashes(_placed(cx, pairs, joint), _FOUR.order) <= clashes(_placed(cx, pairs, alone), _FOUR.order)
            if clashes(_placed(cx, pairs, alone), _FOUR.order) == (0, 0):
                assert joint == alone, "a clean line-by-line seat is kept"


def check_only_a_step_wholly_on_the_home_path_is_joint() -> None:
    cx = _cx({0: 71, 1: 65, 2: 59, 3: 52})
    assert joint_applies(cx=cx, voices=[0, 1, 2])
    assert not joint_applies(cx=replace(cx, home_apex={0: 78, 1: 72}), voices=[0, 1, 2])
    assert not joint_applies(cx=replace(cx, apex=None), voices=[0, 1])


def check_a_line_with_no_in_compass_seat_is_refused() -> None:
    """REJECT: a compass no octave of the line fits."""
    cx = replace(_cx({0: 71, 1: 65, 2: 59, 3: 52}), compass={**_WIDE, 1: (60, 62)})
    with pytest.raises(AssertionError, match="no in-compass seat"):
        joint_seats(cx=cx, lines=[(example_a().lines[0], 1)], level=0, last={})
