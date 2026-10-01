"""L, the planned line (docs/Tier3_Design/figure_memory.md S4.3; A.0 R6, R23), on SYNTHETIC adapters
(tests/line_kernel_test.Synth: positions are MIDI pitches, each onset lists its candidates in order).

The runner is part 0, fixed; the line is part 1, below it; 4/4, so the beat is a quarter.
- With CLASS off, L is G (A.0 R6).
- L cures a planted metric-parallel member with the FEWEST changes, even where the ranker order prefers a
  cure with more; between equal-change cures the ranker order decides at the first onset they differ.
- L never carries an instance G lacks: a cure that would form an L-only x-y-x-y is refused, and the
  member stands; with the history changed so the same cure forms none, L takes it.
- Protections are relative and key by key: a cure worse than G on a state-free key is pruned, and one
  worse on any edge key is refused even where it is lexicographically better.
- A fixed layer keeps G's note; a cure goes round it.
- The final assert refuses a planted disagreement on each of its three reads.
- A layer with no node refuses (L030), naming the onset.
- The forward pass counts every state and edge, exactly; D_d narrows them.
"""
from collections.abc import Hashable, Sequence
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import Note
from planner.line_kernel import Layer, fixed_layer, greedy_line
from planner.line_kernel_assert import assert_line
from planner.line_kernel_solve import LayerCount, count_line, plan_line
from planner.line_kernel_types import Mark, Place
from tests.line_kernel_test import Q, Synth, SynthOnset, heard, window

_METRE: tuple[int, int] = (4, 4)
_ZERO: Fraction = Fraction(0)


def _runner(pitches: Sequence[int], *, start: Fraction = _ZERO) -> dict[int, list[Note]]:
    """Part 0: one quarter per pitch from *start*."""
    return {0: [Note(pitch=p, onset=start + i * Q, duration=Q, voice=0, degree=0) for i, p in enumerate(pitches)]}


def _g(synth: Synth, cands: tuple[tuple[int, ...], ...], *, start: Fraction = _ZERO,
       per: int | None = None) -> tuple[Layer, ...]:
    """G over one span of bar 1: one window, or windows of *per* onsets (a window of three or more
    strikes carries an apex, item 7)."""
    size = per if per is not None else len(cands)
    return greedy_line(adapter=synth, windows=[
        window(bar=1, part=1, start=start + i * Q, w=i // size, cands=cands[i:i + size])
        for i in range(0, len(cands), size)])


def _plan(layers: Sequence[Layer], fixed: dict[int, list[Note]], *, priced: bool = True,
          domain: int | None = None) -> tuple[tuple[int, ...], tuple[int, ...], int]:
    solve = plan_line(layers=heard(layers), fixed=fixed, metre=_METRE, priced=priced, domain=domain)
    return solve.midis, solve.departures, solve.members


# G = (65, 67) under the runner (72, 74): parallel fifths, one metric-class member.
_CURE: tuple[tuple[int, ...], ...] = ((65, 64), (67, 69, 64))


def check_l_is_g_with_class_off() -> None:
    layers = _g(Synth(), _CURE)
    assert _plan(layers, _runner((72, 74)), priced=False) == ((65, 67), (), 1)


def check_l_cures_a_member_at_the_later_onset_by_the_ranker_order() -> None:
    # Two one-change cures: 64 at onset 0, or 69 at onset 1. They first differ at onset 0, where the
    # line that keeps G's 65 (rank 0) is ranked better; at onset 1, 69 (rank 1) beats 64 (rank 2).
    layers = _g(Synth(), _CURE)
    assert _plan(layers, _runner((72, 74))) == ((65, 69), (1,), 0)


def check_l_cures_with_the_fewest_changes_before_the_ranker_order() -> None:
    # G = (64, 67, 69) under (72, 74, 76): the member is 67 -> 69. 55 is vetoed for G, so G takes 67 at
    # rank 1. The ranker order prefers (64, 55, 72) -- rank 0 at onset 1 -- but it changes two notes;
    # 55 alone makes L-only parallel fifths into 69. One change cures: 72 at onset 2, or 65 at onset 1.
    # Two windows, so no window holds the three strikes an apex needs.
    synth = Synth(vetoes=frozenset({(1, 1, 55)}))
    layers = _g(synth, ((64,), (55, 67, 65), (69, 72)), per=2)
    assert [layer.rank for layer in layers] == [0, 1, 0]
    assert _plan(layers, _runner((72, 74, 76))) == ((64, 67, 72), (2,), 0)


def check_the_apex_keeps_g_highest_note() -> None:
    # The same line in ONE window of three strikes: G's apex is 69 at onset 2, so 72 there is pruned
    # (item 7) and the one cure left changes onset 1 to 65.
    synth = Synth(vetoes=frozenset({(1, 1, 55)}))
    layers = _g(synth, ((64,), (55, 67, 65), (69, 72)))
    assert _plan(layers, _runner((72, 74, 76))) == ((64, 65, 69), (1,), 0)


def _history(second: int) -> dict[int, list[Note]]:
    """Part 1 sounds 65 then *second* before the line starts at beat 3; the runner enters with it."""
    fixed = _runner((72, 74), start=2 * Q)
    fixed[1] = [Note(pitch=65, onset=_ZERO, duration=Q, voice=1, degree=0),
                Note(pitch=second, onset=Q, duration=Q, voice=1, degree=0)]
    return fixed


def check_l_never_carries_an_instance_g_lacks() -> None:
    # The only cure, 69 at onset 1, makes part 1 sound 65 69 65 69: an x-y-x-y G does not carry.
    layers = _g(Synth(), ((65,), (67, 69)), start=2 * Q)
    assert _plan(layers, _history(69)) == ((65, 67), (), 1)


def check_l_takes_the_same_cure_where_it_forms_no_instance() -> None:
    layers = _g(Synth(), ((65,), (67, 69)), start=2 * Q)
    assert _plan(layers, _history(71)) == ((65, 69), (1,), 0)


def check_a_cure_worse_on_a_state_free_key_is_pruned() -> None:
    # 69 attacks dissonant where G's 67 is consonant: pruned, so L takes 64.
    def free(onset: SynthOnset, pos: int) -> tuple[Mark, ...]:
        return (Mark(name="attack", level=1 if pos == 69 else 0, form=0),)
    layers = _g(Synth(free=free), _CURE)
    assert _plan(layers, _runner((72, 74))) == ((65, 64), (1,), 0)


def check_a_cure_worse_on_any_edge_key_is_refused() -> None:
    # 69's keys (0, 2) are lexicographically better than G's (1, 1), and worse on the second: refused.
    keys = {67: (1, 1), 69: (0, 2), 64: (1, 1), 65: (0, 0)}

    def edge(onset: SynthOnset, state: Hashable, pos: int) -> tuple[Mark, ...]:
        return tuple(Mark(name="prefix", level=level, form=0) for level in keys[pos])
    layers = _g(Synth(edge=edge), ((65,), (67, 69, 64)))
    assert _plan(layers, _runner((72, 74))) == ((65, 64), (1,), 0)


def _one(cands: tuple[tuple[int, ...], ...], *, quality: frozenset[int] = frozenset(),
         seventh: int | None = None) -> tuple[Layer, ...]:
    return greedy_line(adapter=Synth(), windows=[window(bar=1, part=1, start=_ZERO, cands=cands, quality=quality,
                                                        seventh=seventh)])


def check_a_cure_dropping_a_quality_tone_g_states_is_refused() -> None:
    # G's 67 states the window's quality tone G (pc 7); the cure 69 at onset 1 would drop it, so L cures
    # at onset 0 instead. Without the quality tone, L cures at onset 1 (the ranker order).
    assert _plan(_one(_CURE, quality=frozenset({7})), _runner((72, 74))) == ((64, 67), (0,), 0)
    assert _plan(_one(_CURE), _runner((72, 74))) == ((65, 69), (1,), 0)


def check_a_seventh_left_other_than_down_by_step_is_refused() -> None:
    # G = (65, 64) under (72, 71): parallel fifths down; 65 is the window chord's seventh (pc 5). Of the
    # cures, 69 leads it up and 62 leaps down from it: both L-only instances. 63 steps down: taken.
    assert _plan(_one(((65,), (64, 69, 62, 63)), seventh=5), _runner((72, 71))) == ((65, 63), (1,), 0)
    assert _plan(_one(((65,), (64, 69, 62)), seventh=5), _runner((72, 71))) == ((65, 64), (), 1)
    assert _plan(_one(((65,), (64, 69, 62))), _runner((72, 71))) == ((65, 69), (1,), 0)


def check_a_fixed_layer_keeps_g_and_the_cure_goes_round_it() -> None:
    planned = _g(Synth(), ((65, 64),))
    shadow = fixed_layer(place=Place(part=1, bar=1, onset=Q, end=2 * Q, window=(1, 1), quality=frozenset(),
                                     seventh=None), pick=67, midi=67)
    assert _plan((*planned, shadow), _runner((72, 74))) == ((64, 67), (0,), 0)


def check_d0_admits_no_departure() -> None:
    layers = _g(Synth(), _CURE)
    assert _plan(layers, _runner((72, 74)), domain=0) == ((65, 67), (), 1)


def check_the_final_assert_refuses_a_class_total_off_the_checker() -> None:
    layers = _g(Synth(), _CURE)
    with pytest.raises(AssertionError, match="find_pair_metric_parallels counts 1"):
        assert_line(layers=heard(layers), fixed=_runner((72, 74)), metre=_METRE, sounds=(65, 67), members=0)


def check_the_final_assert_refuses_a_parallel_g_lacks() -> None:
    layers = _g(Synth(), ((65,), (69, 67)))           # G = (65, 69): no parallel
    with pytest.raises(AssertionError, match="find_pair_parallels names 'parallel fifths"):
        assert_line(layers=heard(layers), fixed=_runner((72, 74)), metre=_METRE, sounds=(65, 67), members=1)


def check_the_final_assert_refuses_an_instance_g_lacks() -> None:
    layers = _g(Synth(), ((65,), (67, 69)), start=2 * Q)
    with pytest.raises(AssertionError, match="'xyxy' instance at onset 3/4"):
        assert_line(layers=heard(layers), fixed=_history(69), metre=_METRE, sounds=(65, 69), members=0)


def check_the_final_assert_passes_g() -> None:
    layers = _g(Synth(), _CURE)
    assert_line(layers=heard(layers), fixed=_runner((72, 74)), metre=_METRE, sounds=(65, 67), members=1)


def check_a_layer_with_no_node_refuses_naming_the_onset() -> None:
    # G's recorded state at onset 0 earns a key no path of L reaches, so the layer has no node.
    def edge(onset: SynthOnset, state: Hashable, pos: int) -> tuple[Mark, ...]:
        return (Mark(name="prefix", level=0 if state == "forged" else 1, form=0),)
    layers = _g(Synth(edge=edge), _CURE)
    forged = (replace(layers[0], state="forged"), *layers[1:])
    with pytest.raises(AssertionError, match=r"no admissible node at second_voice v1 bar 1 onset 0"):
        plan_line(layers=heard(forged), fixed=_runner((72, 74)), metre=_METRE, priced=True, domain=None)
    with pytest.raises(AssertionError, match=r"no admissible node at second_voice v1 bar 1 onset 0"):
        count_line(layers=heard(forged), fixed=_runner((72, 74)), metre=_METRE, domain=None)


# Four ascending onsets in two windows (no apex), two candidates each, G first: the four-note run is
# read (items 10, 11), so each departure is remembered until its last onset, and no instance forms.
_RUN: tuple[tuple[int, ...], ...] = ((60, 62), (64, 65), (67, 69), (71, 72))


def check_the_forward_pass_counts_every_state_and_edge() -> None:
    layers = _g(Synth(), _RUN, per=2)
    assert count_line(layers=heard(layers), fixed={}, metre=_METRE, domain=None) == (
        LayerCount(states=2, edges=2), LayerCount(states=4, edges=4), LayerCount(states=8, edges=8),
        LayerCount(states=2, edges=16))


def check_the_forward_pass_under_d1_and_d0() -> None:
    layers = _g(Synth(), _RUN, per=2)
    assert count_line(layers=heard(layers), fixed={}, metre=_METRE, domain=1) == (
        LayerCount(states=2, edges=2), LayerCount(states=3, edges=3), LayerCount(states=4, edges=4),
        LayerCount(states=2, edges=5))
    assert count_line(layers=heard(layers), fixed={}, metre=_METRE, domain=0) == (LayerCount(states=1, edges=1),) * 4


def check_a_negative_domain_is_refused() -> None:
    with pytest.raises(AssertionError, match="d >= 0"):
        count_line(layers=heard(_g(Synth(), _RUN, per=2)), fixed={}, metre=_METRE, domain=-1)


def check_a_fixed_note_on_a_line_onset_is_refused() -> None:
    layers = _g(Synth(), _CURE)
    fixed = _runner((72, 74))
    fixed[1] = [Note(pitch=60, onset=_ZERO, duration=Q, voice=1, degree=0)]
    with pytest.raises(AssertionError, match="two notes at one onset"):
        plan_line(layers=heard(layers), fixed=fixed, metre=_METRE, priced=True, domain=None)
