# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The episode march at FOUR parts (the N=4 fold): two parts weave the model's cells, the other two hold dwells.

The N=4 woven complex is a 3-LINE complex sounding over four parts (S, CS1, CS2; the fourth part completes the
harmony), so the synthetic fixture is Example A's three lines over Example B's four-part register plan. Each copy
offers its support PAIR in the mined 4-part preference order (`weave_support.load_support_shares_4v`), and
`weave_dwell.dwell_pair` draws the pair.

Must-pass: a march survives; every copy has one or two dwells (the second support RESTS where no tone is clear of the
moving cells, W-4) on distinct parts and two weaving parts carrying cells; each dwell sits on its own side of the copy's
attacking pair and is CLEAR of the cells moving past it (no unison, no second against a note longer than a semiquaver);
the holding pair rotates across copies; a rotation plan's owner (runner) never holds; `held_clear` passes a semiquaver
at a second and an octave.
Must-reject: a support set of the wrong size for the part count (one part offered at four parts); `held_clear` refuses
a unison and a second against a quaver.
"""
from fractions import Fraction
from itertools import islice

import pytest

from weave import weaver_episode
from weave.weave_complex import WeaveComplex, example_a, example_b
from weave.weave_dwell import held_clear, support_side
from weave.weave_episode import sequence_models
from weave.weave_march import march_notes
from weave.weave_note import Placed
from weave.weaver_episode import march_candidates

_COPIES: int = 4


def _four_part() -> WeaveComplex:
    a, b = example_a(), example_b()
    return WeaveComplex(lines=a.lines, key=a.key, metre=a.metre, compass=b.compass, bands=b.bands,
                        centres=b.centres, parts=b.parts)


def _copies(block: list[Placed], cx: WeaveComplex) -> dict[Fraction, list[Placed]]:
    stride: Fraction = Fraction(cx.metre[0], cx.metre[1]) / 2
    out: dict[Fraction, list[Placed]] = {}
    for p in block:
        out.setdefault(p.onset // stride, []).append(p)
    return out


def _first_march(cx: WeaveComplex) -> list[Placed]:
    weaver_episode._MODEL_MEMO.clear()
    kept = list(islice(march_candidates(cx=cx, onset=Fraction(0), copies=_COPIES, direction=-1, seed=0,
                                        used=frozenset(), last={}), 1))
    assert kept, "no 4-part march survives on the synthetic complex"
    return kept[0][0]


def check_a_four_part_march_holds_two_dwells_per_copy_on_their_own_sides() -> None:
    cx = _four_part()
    block = _first_march(cx)
    pairs: set[tuple[int, ...]] = set()
    for copy, notes in sorted(_copies(block, cx).items()):
        dwells = [p for p in notes if p.role == "dwell"]
        assert 1 <= len(dwells) <= 2 and len({d.voice for d in dwells}) == len(dwells), (
            copy, [(d.voice, d.pitch) for d in dwells])
        for d in dwells:
            moving = [p for p in notes if p.role != "dwell" and p.onset < d.off and p.off > d.onset]
            assert held_clear(d.pitch, moving), (copy, d.voice, d.pitch, [(p.voice, p.pitch, p.duration) for p in moving])
        weaving = sorted({p.voice for p in notes if p.role != "dwell"})
        assert len(weaving) == 2 and not set(weaving) & {d.voice for d in dwells}, (copy, weaving)
        heads = {v: min((p for p in notes if p.voice == v), key=lambda p: p.onset).pitch for v in weaving}
        upper, lower = max(heads.values()), min(heads.values())
        for d in dwells:
            side = support_side(support=d.voice, weave_voices=(weaving[0], weaving[1]), parts=cx.parts)
            assert {"above": d.pitch >= upper, "between": lower <= d.pitch <= upper,
                    "below": d.pitch <= lower}[side], (copy, d.voice, side, d.pitch, upper, lower)
        pairs.add(tuple(sorted(d.voice for d in dwells)))
    assert len(pairs) > 1, f"the holding pair never rotates: {pairs}"


def check_a_four_part_runner_never_holds() -> None:
    cx = _four_part()
    runner: int = cx.parts.order[1]
    block = _first_march(WeaveComplex(**{**cx.__dict__, "owners": {1: runner, 2: runner, 3: runner}}))
    assert not [p for p in block if p.role == "dwell" and p.voice == runner]


def check_a_one_part_support_at_four_parts_is_refused() -> None:
    cx = _four_part()
    model = next(m for m in sequence_models(cx, copies=1) if m[2] == -1)
    with pytest.raises(AssertionError, match="holds 2 supports"):
        march_notes(cx=cx, model=model, orders=(((3,),),), onset=Fraction(0), prov="m", last={})


def _moving(pitch: int, duration: Fraction) -> Placed:
    return Placed(pitch=pitch, onset=Fraction(0), duration=duration, voice=0, degree=1, role="S", prov="m", local_key="C")


def check_held_clear_refuses_a_unison_and_a_second_against_a_quaver() -> None:
    assert not held_clear(60, [_moving(60, Fraction(1, 16))])          # a unison, however short
    assert not held_clear(60, [_moving(62, Fraction(1, 8))])           # a second against a quaver
    assert not held_clear(60, [_moving(59, Fraction(1, 4))])           # a semitone against a crotchet


def check_held_clear_passes_a_semiquaver_at_a_second_and_an_octave() -> None:
    assert held_clear(60, [_moving(62, Fraction(1, 16))])              # a passing semiquaver
    assert held_clear(60, [_moving(72, Fraction(1, 2)), _moving(64, Fraction(1, 4))])
    assert held_clear(60, [])
