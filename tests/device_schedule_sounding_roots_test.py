"""composition_model.device_schedule_sounding_roots: the body's roots as they SOUND, stated before the walk (#0527).

`fixed_body_roots` states every body bar a later pass fixes, each through the predicate that pass fires on:
the final prep's V/V (approach-guarded) and V on a two-bar final that does not prepare itself, the gather's
V7 ... I (held after its first V7) on a gather ending, else the terminal contract (5, 1) truncated to the
terminal key region; and each voiced seam's pivot (the outgoing key's supertonic on the last outgoing bar),
voiced only out of a family that can spin the raised leading tone and never into a bar an authored approach
owns. `plan_body_roots` walks the body against them.

Every positive case sits beside the construction it must REJECT (E007): a self-prepared final takes no prep,
a dialogue block voices no pivot (and the same device voices one under the contract that re-textures it), a
seam arriving on the prep's V/V or the gather's first V7 is not voiced (the same seam one bar earlier is),
and the sounding-law probe over a walked body refuses a doctored one.
"""
from __future__ import annotations

import dataclasses
import random
from fractions import Fraction

from common.constants_two_voice_contract import CONTRACT_FIXED_LEAPING_BASS, CONTRACT_SWAP_DIALOGUE
from common.domain import CadenceSpec, GestureCell, ResolvedBrief
from common.testing.dto_builders import a_brief, a_cadence_spec
from composition_model.device_schedule_gather import gather_block_range
from composition_model.device_schedule_sounding_roots import BodyRoots, fixed_body_roots, plan_body_roots
from planner.fixed_roots import Approach, FixedRoot, approach_admits, final_approach, root_set
from planner.key_planner import key_at_bar
from theory.grid_harmony import natural_scale_pcs

Block = tuple[int, int, str]
Journey = list[tuple[int, str]]

_SPIN: str = "D.sequence.down"      # spun_parallel: can spin the raised leading tone
_TRADE: str = "D.trade"             # spun_dialogue under the swap dialogue: cannot
_PEDAL: str = "D.pedal"             # the gather
_SLICE: str = "motion_preludes"     # a prelude slice with a break grammar
# The texture preset of each contract, both of which close on the held-foundation GATHER (`pre_cadence_gather`,
# K2: whether a piece gathers is its preset's, no longer a list of slices).
_TEXTURE_OF_CONTRACT: dict[str, str] = {CONTRACT_SWAP_DIALOGUE: "runner_companions_2v",
                                        CONTRACT_FIXED_LEAPING_BASS: "leaping_bass_2v"}
_SELF_PREPARED: str = "cadenza_composta"
_FINAL_BARS: int = 2                # the final that takes the prep
_LONG_FINAL_BARS: int = 3           # a final that does not
_MAX_ROOT_RUN: int = 1              # the device-schedule body's one-root-per-bar contract
_V_OF_V, _DOMINANT, _TONIC = 2, 5, 1
_PIVOT: int = 2                     # V of the incoming key: the outgoing key's supertonic
_SEEDS: tuple[int, ...] = tuple(range(1, 9))
# pitch classes
_D, _E, _F, _G, _B = 2, 4, 5, 7, 11
_PROBE: GestureCell = GestureCell(intervals=(2, -1, 2, -1), durations=(Fraction(1, 8),) * 5)


def _brief(*, home: str, seed: int = 1, contract: str = CONTRACT_SWAP_DIALOGUE) -> ResolvedBrief:
    return dataclasses.replace(a_brief(home_key=home, seed=seed, contract=contract),
                               schedule_type=_SLICE, texture=_TEXTURE_OF_CONTRACT[contract],
                               body_max_root_run=_MAX_ROOT_RUN)


def _final(*, body_last: int, key: str, bars: int = _FINAL_BARS, template: str | None = None) -> CadenceSpec:
    """The piece's final, abutting the body's last bar."""
    return a_cadence_spec(bar=body_last + bars, local_key=key, bars=bars, template=template)


def _fixed(*, blocks: list[Block], journey: Journey, final: CadenceSpec, brief: ResolvedBrief,
           gather: tuple[int, int] | None = None) -> dict[int, FixedRoot]:
    return fixed_body_roots(blocks=blocks, cadences=[final], key_journey=journey, brief=brief, gather=gather)


def _prep(*, last: int, key: str) -> dict[int, FixedRoot]:
    """The final prep's two bars: V/V approach-guarded, then V."""
    return {last - 1: FixedRoot(key=key, degree=_V_OF_V, approach=final_approach(home=key)),
            last: FixedRoot(key=key, degree=_DOMINANT)}


# ---- the tail --------------------------------------------------------------------------------------------

def check_the_final_approach_forbids_v_vii_the_v_of_v_root_and_the_cross_relation() -> None:
    """C: roots D, G, B and the natural F the V/V raises; Am: B, E, G and the naturals D, F its V/V raises."""
    assert final_approach(home="C") == Approach(roots=frozenset({_D, _G, _B}), members=frozenset({_F}))
    assert final_approach(home="Am") == Approach(roots=frozenset({_B, _E, _G}), members=frozenset({_D, _F}))


def check_a_two_bar_final_states_the_prep_tail() -> None:
    """L-1 is the home V/V carrying the final approach, L the home V -- in major and in minor. MUST-REJECT: a
    self-prepared final (it opens on its own pre-dominant) takes no prep; its tail is the terminal contract."""
    blocks: list[Block] = [(1, 4, _SPIN), (5, 4, _SPIN)]
    for home in ("C", "Am"):
        final = _final(body_last=8, key=home)
        assert _fixed(blocks=blocks, journey=[(1, home)], final=final, brief=_brief(home=home)) == _prep(
            last=8, key=home)
    composta = _final(body_last=8, key="C", template=_SELF_PREPARED)
    assert _fixed(blocks=blocks, journey=[(1, "C")], final=composta, brief=_brief(home="C")) == {
        7: FixedRoot(key="C", degree=_DOMINANT), 8: FixedRoot(key="C", degree=_TONIC)}


def check_a_gather_ending_states_its_arc_held_and_no_prep() -> None:
    """A three-bar D.pedal gather: home V7, V7 held, I -- and no V/V anywhere, though the final is a two-bar one
    that would otherwise take the prep. MUST-REJECT: the same blocks without the gather take the prep."""
    blocks: list[Block] = [(1, 4, _SPIN), (5, 4, _SPIN), (9, 3, _PEDAL)]
    final = _final(body_last=11, key="C")
    arc = _fixed(blocks=blocks, journey=[(1, "C")], final=final, brief=_brief(home="C"), gather=(9, 3))
    assert arc == {9: FixedRoot(key="C", degree=_DOMINANT), 10: FixedRoot(key="C", degree=_DOMINANT, hold=True),
                   11: FixedRoot(key="C", degree=_TONIC)}
    assert all(root.approach is None for root in arc.values())
    assert _fixed(blocks=blocks, journey=[(1, "C")], final=final, brief=_brief(home="C")) == _prep(last=11, key="C")


def check_a_final_without_prep_or_gather_states_the_terminal_contract_in_its_key_region() -> None:
    """A three-bar final takes no prep: the body closes V -> I of the key it ends in. MUST-REJECT: a terminal key
    region one bar long takes the contract's last degree only -- a close is truncated from the front."""
    blocks: list[Block] = [(1, 4, _SPIN), (5, 4, _SPIN)]
    final = _final(body_last=8, key="C", bars=_LONG_FINAL_BARS)
    assert _fixed(blocks=blocks, journey=[(1, "C")], final=final, brief=_brief(home="C")) == {
        7: FixedRoot(key="C", degree=_DOMINANT), 8: FixedRoot(key="C", degree=_TONIC)}
    assert _fixed(blocks=blocks, journey=[(1, "G"), (8, "C")], final=final, brief=_brief(home="C")) == {
        8: FixedRoot(key="C", degree=_TONIC)}


# ---- the pivots ------------------------------------------------------------------------------------------

def check_a_fifth_up_seam_out_of_a_spinning_block_sounds_its_pivot() -> None:
    """C -> G at bar 3 out of a spun_parallel block: bar 2 sounds C's supertonic (V of G). MUST-REJECT: a seam
    that is not a fifth up (G -> C, a fifth down) voices no pivot."""
    blocks: list[Block] = [(1, 2, _SPIN), (3, 2, _SPIN), (5, 4, _SPIN)]
    final = _final(body_last=8, key="C")
    voiced = _fixed(blocks=blocks, journey=[(1, "C"), (3, "G"), (5, "C")], final=final, brief=_brief(home="C"))
    assert voiced == {2: FixedRoot(key="C", degree=_PIVOT), **_prep(last=8, key="C")}
    down = _fixed(blocks=blocks, journey=[(1, "G"), (3, "C")], final=final, brief=_brief(home="C"))
    assert down == _prep(last=8, key="C")


def check_a_seam_out_of_a_dialogue_block_is_not_voiced_under_the_swap_dialogue() -> None:
    """D.trade wears spun_dialogue under the swap dialogue, whose moving peer would false-relate on the leading
    tone: no pivot. MUST-REJECT: under the fixed leaping bass the same device wears the leaping bass, and the
    pivot is voiced -- the family is the contract's, read through `device_family`."""
    blocks: list[Block] = [(1, 2, _TRADE), (3, 2, _SPIN), (5, 4, _SPIN)]
    journey: Journey = [(1, "C"), (3, "G"), (5, "C")]
    final = _final(body_last=8, key="C")
    dialogue = _fixed(blocks=blocks, journey=journey, final=final, brief=_brief(home="C"))
    assert dialogue == _prep(last=8, key="C")
    leaping = _fixed(blocks=blocks, journey=journey, final=final,
                     brief=_brief(home="C", contract=CONTRACT_FIXED_LEAPING_BASS))
    assert leaping == {2: FixedRoot(key="C", degree=_PIVOT), **_prep(last=8, key="C")}


def check_a_seam_arriving_on_the_prep_is_not_voiced() -> None:
    """F -> C arriving on bar 7, the prep's V/V: the V/V is itself the joint, so no pivot sounds V before it.
    MUST-REJECT: the same seam one bar earlier arrives on a free bar and IS voiced (bar 5 sounds F's
    supertonic)."""
    blocks: list[Block] = [(1, 4, _SPIN), (5, 4, _SPIN)]
    final = _final(body_last=8, key="C")
    on_prep = _fixed(blocks=blocks, journey=[(1, "C"), (3, "F"), (7, "C")], final=final, brief=_brief(home="C"))
    assert on_prep == _prep(last=8, key="C")
    earlier = _fixed(blocks=blocks, journey=[(1, "C"), (3, "F"), (6, "C")], final=final, brief=_brief(home="C"))
    assert earlier == {5: FixedRoot(key="F", degree=_PIVOT), **_prep(last=8, key="C")}


def check_a_seam_arriving_on_the_gather_is_not_voiced() -> None:
    """F -> C arriving on the gather's first V7: the gather authors the approach. MUST-REJECT: the same seam one
    bar earlier IS voiced."""
    blocks: list[Block] = [(1, 4, _SPIN), (5, 4, _SPIN), (9, 3, _PEDAL)]
    final = _final(body_last=11, key="C")
    gather = (9, 3)
    arc = _fixed(blocks=blocks, journey=[(1, "C")], final=final, brief=_brief(home="C"), gather=gather)
    on_gather = _fixed(blocks=blocks, journey=[(1, "C"), (5, "F"), (9, "C")], final=final, brief=_brief(home="C"),
                       gather=gather)
    assert on_gather == arc
    earlier = _fixed(blocks=blocks, journey=[(1, "C"), (5, "F"), (8, "C")], final=final, brief=_brief(home="C"),
                     gather=gather)
    assert earlier == {7: FixedRoot(key="F", degree=_PIVOT), **arc}


# ---- the walk against them -------------------------------------------------------------------------------

# Four-bar blocks, which no climax panel widens, so the break plan leaves the tiling as given.
_BODY: list[Block] = [(1, 4, _SPIN), (5, 4, _TRADE), (9, 4, _SPIN), (13, 4, _SPIN)]
_GATHERED: list[Block] = [(1, 4, _SPIN), (5, 4, _TRADE), (9, 4, _SPIN), (13, 3, _PEDAL)]
# C -> G out of a spun block (voiced, bar 4), G -> F (not a fifth up), F -> C out of a spun block (voiced on bar
# 12 before a free arrival; not voiced where the arrival is the gather's first V7).
_C_JOURNEY: Journey = [(1, "C"), (5, "G"), (9, "F"), (13, "C")]
_AM_JOURNEY: Journey = [(1, "Am"), (5, "Em"), (9, "Dm"), (13, "Am")]
_PIVOT_BAR: int = 4
_BEFORE_PREP_BAR: int = 14          # the bar before _BODY's V/V
_HELD_BAR: int = 14                 # _GATHERED's second V7


def _plan(*, blocks: list[Block], journey: Journey, home: str, seed: int) -> BodyRoots:
    last: int = blocks[-1][0] + blocks[-1][1] - 1
    return plan_body_roots(
        blocks=blocks, probe=_PROBE, key_journey=journey, cadences=[_final(body_last=last, key=home)],
        brief=_brief(home=home, seed=seed), total_bars=last + _FINAL_BARS, content_rng=random.Random(seed))


def _sounding_faults(*, body: BodyRoots, journey: Journey) -> list[str]:
    """Where a walked body does not sound its plan: a fixed bar walked on another degree, two adjacent bars
    sharing a root outside an authored hold (the body's run cap is one), or the bar before an approach-guarded
    root that its approach refuses."""
    start: int = body.blocks[0][0]
    faults: list[str] = []
    before: frozenset[int] = frozenset()
    for i, degree in enumerate(body.roots):
        bar: int = start + i
        fixed: FixedRoot | None = body.fixed.get(bar)
        here: frozenset[int] = (root_set(key=key_at_bar(journey, bar), degree=degree) if fixed is None
                                else frozenset({natural_scale_pcs(fixed.key)[fixed.degree - 1]}))
        approach: Approach | None = fixed.approach if fixed is not None else None
        checks: tuple[tuple[bool, str], ...] = (
            (fixed is not None and fixed.degree != degree,
             f"bar {bar} walks degree {degree} over its fixed root {fixed}"),
            (bool(before & here) and not (fixed is not None and fixed.hold),
             f"bars {bar - 1}-{bar} share root {sorted(before & here)}"),
            (approach is not None and i > 0 and not approach_admits(
                approach=approach, key=key_at_bar(journey, bar - 1), degree=body.roots[i - 1]),
             f"bar {bar - 1} (degree {body.roots[i - 1]}) may not approach {fixed}"),
        )
        faults.extend(message for failed, message in checks if failed)
        before = here
    return faults


def check_the_walk_states_every_fixed_root_and_sounds_one_root_per_bar() -> None:
    """Over eight seeds, a modulating body in C and in Am: the tiling the break plan leaves alone, the fixed roots
    the pivots (a fifth-up seam out of a spun block; not out of the trade) and the prep state, each walked
    verbatim, no barline sounding one root twice, the bar before the V/V one the final approach admits (C: I,
    iii, vi; Am: i, III), and the walk a pure function of its stream (A005)."""
    cases: tuple[tuple[str, Journey, dict[int, FixedRoot]], ...] = (
        ("C", _C_JOURNEY,
         {4: FixedRoot(key="C", degree=_PIVOT), 12: FixedRoot(key="F", degree=_PIVOT), **_prep(last=16, key="C")}),
        ("Am", _AM_JOURNEY,
         {4: FixedRoot(key="Am", degree=_PIVOT), 12: FixedRoot(key="Dm", degree=_PIVOT),
          **_prep(last=16, key="Am")}),
    )
    for home, journey, expected in cases:
        for seed in _SEEDS:
            body = _plan(blocks=_BODY, journey=journey, home=home, seed=seed)
            where = (home, seed, body.roots)
            assert body.blocks == _BODY, where
            assert body.fixed == expected, where
            assert body.authored == frozenset(), where
            assert len(body.roots) == sum(bars for _s, bars, _d in _BODY), where
            assert _sounding_faults(body=body, journey=journey) == [], (where, _sounding_faults(body=body,
                                                                                               journey=journey))
            assert _plan(blocks=_BODY, journey=journey, home=home, seed=seed) == body, where


def check_a_gather_ending_walks_into_its_arc_and_marks_it_authored() -> None:
    """The gather's bars are authored (the grid's prep and pivots stay off them), its arc is walked verbatim, the
    F -> C seam arriving on its first V7 is not voiced, and no V/V is stated."""
    journey: Journey = _C_JOURNEY
    brief = _brief(home="C")
    assert gather_block_range(blocks=_GATHERED, brief=brief) == (13, 3)
    expected: dict[int, FixedRoot] = {
        4: FixedRoot(key="C", degree=_PIVOT), 13: FixedRoot(key="C", degree=_DOMINANT),
        14: FixedRoot(key="C", degree=_DOMINANT, hold=True), 15: FixedRoot(key="C", degree=_TONIC)}
    for seed in _SEEDS:
        body = _plan(blocks=_GATHERED, journey=journey, home="C", seed=seed)
        where = (seed, body.roots)
        assert body.blocks == _GATHERED, where
        assert body.fixed == expected, where
        assert body.authored == frozenset({13, 14, 15}), where
        assert _sounding_faults(body=body, journey=journey) == [], (where, _sounding_faults(body=body,
                                                                                           journey=journey))


def check_the_sounding_probe_rejects_a_doctored_body() -> None:
    """MUST-REJECT: the probe the two walks pass is not vacuous. On a real walked body it refuses a fixed bar
    walked on another degree, a bar re-walked onto its predecessor's root, the gather's hold un-held, and the bar
    before the V/V moved to the home V."""
    journey: Journey = _C_JOURNEY
    body = _plan(blocks=_BODY, journey=journey, home="C", seed=_SEEDS[0])
    assert _sounding_faults(body=body, journey=journey) == []
    moved_pivot = _rewalked(body=body, bar=_PIVOT_BAR, degree=_TONIC)
    assert any("fixed root" in f for f in _sounding_faults(body=moved_pivot, journey=journey))
    repeated = _rewalked(body=body, bar=body.blocks[0][0] + 1, degree=body.roots[0])
    assert any("share root" in f for f in _sounding_faults(body=repeated, journey=journey))
    approached_by_v = _rewalked(body=body, bar=_BEFORE_PREP_BAR, degree=_DOMINANT)
    assert any("may not approach" in f for f in _sounding_faults(body=approached_by_v, journey=journey))
    gathered = _plan(blocks=_GATHERED, journey=journey, home="C", seed=_SEEDS[0])
    assert _sounding_faults(body=gathered, journey=journey) == []
    unheld = dataclasses.replace(gathered, fixed={
        **gathered.fixed, _HELD_BAR: FixedRoot(key="C", degree=_DOMINANT)})
    assert any("share root" in f for f in _sounding_faults(body=unheld, journey=journey))


def _rewalked(*, body: BodyRoots, bar: int, degree: int) -> BodyRoots:
    """*body* with *degree* walked on absolute *bar* in place of what the walk drew there."""
    i: int = bar - body.blocks[0][0]
    return dataclasses.replace(body, roots=(*body.roots[:i], degree, *body.roots[i + 1:]))
