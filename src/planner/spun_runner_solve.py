"""The runner plan's one SOLVER and its candidate type (docs/Tier3_Design/figure_memory.md S3.1 "Solver"), shared by
LINE (`planner.spun_runner_line`) and CHORALE (`planner.spun_runner_chorale`).

Per part, a deterministic Viterbi over its statements in time order. A node is one statement (a develop window's
march is one node: its later statements are not choices); a `Choice` carries its window, its window's first member
and the bar's shift (so every hard rule is exact in the state), its anchors or voicing, its raw notes and its own
cost. The state is (the previous choice, this one) -- the approved entry programme's shape
(praeludium_figure_entry.md) -- so a step sees three consecutive statements. Costs are integer tuples compared lexicographically (LINE's one sum;
CHORALE's (VL, that sum)); exact ties keep the earlier candidate, the approved DP's own rule. No draw, no salt.
"""
from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from common.domain_line_plan import RawNote
from common.domain_note import Note
from planner.spun_runner_geometry import RunnerWindow

Cost = tuple[int, ...]


@dataclass(frozen=True)
class Choice:
    """One candidate of one node: its window, its window's first member and the bar's shift (carried), its own
    anchors (LINE) or voicing (CHORALE), its raw notes, its strands' MIDI (CHORALE; () in LINE) and its own cost."""
    bar: int
    w: int
    head: bool
    member: int
    shift: int
    anchors: tuple[int, ...]
    raw: tuple[RawNote, ...]
    notes: tuple[Note, ...]
    pitches: tuple[int, ...]
    own: int


# A transition's step: the cost the third choice adds after the two before it (None at the part's start), or the name
# of the hard rule it breaks.
Step = Callable[[Choice | None, Choice | None, Choice], Cost | str]


def choice(*, rw: RunnerWindow, head: bool, member: int, shift: int, anchors: tuple[int, ...],
           raw: tuple[RawNote, ...], own: int, pitches: tuple[int, ...]) -> Choice | None:
    """The candidate, or None where a note leaves the runner's compass (it is no candidate, R13)."""
    inst = rw.frame.fig_inst
    if not raw or min(n[2] for n in raw) < inst.sounding_low or max(n[2] for n in raw) > inst.sounding_high:
        return None
    return Choice(bar=rw.bar, w=rw.w, head=head, member=member, shift=shift, anchors=anchors, raw=raw, own=own,
                  pitches=pitches, notes=tuple(Note(pitch=m, onset=o, duration=d, voice=rw.part, degree=g)
                                               for o, d, m, g in raw))


def node_of(*, rw: RunnerWindow, s: int, found: list[Choice | None]) -> tuple[Choice, ...]:
    """Statement *s* of *rw*'s node from its built candidates, refused where none survives the compass (L030)."""
    kept = tuple(c for c in found if c is not None)
    assert kept, (f"runner v{rw.part} bar {rw.bar} w{rw.w} s{s}: no candidate ({len(found)} built, every one "
                  f"outside the runner's compass or refused by the mode's rules)")
    return kept


def solve(*, nodes: Sequence[tuple[Choice, ...]], step: Step, part: int) -> list[Choice]:
    """The cheapest path over *nodes*, exact ties to the earlier candidate; a layer every transition breaks is refused
    with each rule's count (L030)."""
    layers: list[dict] = [{(None, k): (step(None, None, c), None) for k, c in enumerate(nodes[0])}]
    for i in range(1, len(nodes)):
        layer, broken = {}, Counter()
        for (pp, p), (cost, _b) in layers[-1].items():
            for k, c in enumerate(nodes[i]):
                got = step(None if pp is None else nodes[i - 2][pp], nodes[i - 1][p], c)
                broken.update([got] if isinstance(got, str) else [])
                total = cost if isinstance(got, str) else tuple(a + b for a, b in zip(cost, got))
                if not isinstance(got, str) and ((p, k) not in layer or total < layer[(p, k)][0]):
                    layer[(p, k)] = (total, (pp, p))
        assert layer, f"runner v{part} bar {nodes[i][0].bar} w{nodes[i][0].w}: every path breaks {dict(broken)}"
        layers.append(layer)
    state = min(layers[-1], key=lambda s: layers[-1][s][0])
    path = [state[1]]
    for layer in reversed(layers[1:]):
        state = layer[state][1]
        path.append(state[1])
    return [node[k] for node, k in zip(nodes, reversed(path))]
