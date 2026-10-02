"""The TACET node (`register_script_costs_spans.tacet_nodes`; prelude_voices.md S10 S1.4): one voiceless DPSpan per bar of
a span whose walk voice is tacet -- one empty state at cost 0, sharing no voice with a neighbour, so no seam edge
crosses it (register_script_solve's tacet promise), and the assembly leaves its bars None. Built by the walk span
builder since S1.4 B3 (`register_tacet_span_test`); the S1.4 dark reporter read it first.

The node's SHAPE and its ASSEMBLY are held here. The solve across it is held to the brute force `register_dp_test`
owns (its `_instances` carry a tacet node mid-chain and at the tail), never to a second oracle written here (A007).
"""
from common.testing.dto_builders import a_figuration_spec, a_scoring
from planner.register_script_costs import DPSpan
from planner.register_script_costs_spans import tacet_nodes
from planner.register_script_solve import _states, assemble_script, solve_placements


def _span(*, bar: int, seats: tuple[int, ...]) -> DPSpan:
    """One bar walking v1 over *seats*, home the lowest."""
    return DPSpan(bars=(bar,), voices=(1,), candidates={1: seats}, home_seat={1: seats[0]},
                  window={1: {s: (s - 5, s + 5) for s in seats}})


def check_a_tacet_span_is_one_voiceless_node_per_bar() -> None:
    nodes = tacet_nodes(fg=a_figuration_spec(start_bar=19, bars=2))
    assert nodes == [DPSpan(bars=(19,), voices=(), candidates={}, home_seat={}, window={}),
                     DPSpan(bars=(20,), voices=(), candidates={}, home_seat={}, window={})]
    assert all(node.admissible is None and node.edge_admissible is None and node.free_voices is None for node in nodes)
    assert [_states(node) for node in nodes] == [[()], [()]], "one empty state per node"


def check_the_assembly_leaves_a_tacet_nodes_bars_none() -> None:
    """The walk sounds at bars 1 and 3; bar 2, a tacet node, seats nothing and is None for every voice -- never
    forward-filled."""
    (tacet,) = tacet_nodes(fg=a_figuration_spec(start_bar=2, bars=1))
    spans = (_span(bar=1, seats=(48,)), tacet, _span(bar=3, seats=(48,)))
    chosen = solve_placements(spans)
    assert chosen[1] == {}, "the tacet node seats nothing"
    script = assemble_script(spans=spans, chosen=chosen, events=(), scoring=a_scoring(), total_bars=3)
    assert [window is None for window in script.bars[1]] == [False, True, False]
    assert script.bars[0] == (None, None, None)
