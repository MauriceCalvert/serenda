"""The grip SEARCH over one span: an exact dynamic programme over both hands at once (G3d,
`docs/Tier3_Design/scarlatti_grips/design.md` S6.6).

The timeline is the union of both hands' planned onsets; at each, every joint choice ("none" or a surviving
candidate, per hand planned there) is tried from every state. A STATE is each hand's last decision (its line note
and choice: what the other hand's later grips are judged against while it sounds, and what the left hand's class
relation reads) and the struck-2nd obligations still open. It is exhaustive -- no beam, no budget, no greedy
completion (2026-10-08): the state space is small (a few candidates per hand, a handful of obligations).

HARD (a transition that breaks one is dropped -- only checker ERROR kinds and playability, the 2026-10-07 ruling): a
key in both hands, an unresolved struck 2nd (`surface_grip_cost.verdict`); the candidates' own (reach, warrant) were
applied when they were built. "None" is always legal, so a path always completes.

The OBJECTIVE is lexicographic, no weight: W, the WARNING units the grips add (a checker verdict); then U, the planned
onsets left unstruck (the plan's measured density, a likelihood); then S, the style in nats (the candidates', plus the
left hand's -log P(class kept or changed) to the previous grip of its run; the left hand's planned TARGET shape costs
0 in all, ruling D2, so it is struck unless it is dropped or loses on W or U). A warning-making grip loses to "none"
because "none" adds no warning; ties go to the earlier choice (candidate order, "none" first).

*options* is keyed by (voice, line index) of each planned onset.
"""
from __future__ import annotations

import math
from itertools import groupby, product

from checker.piece_checker_sonority import steps_on_any
from common.domain_grip_plan import GripStyle
from common.grip_classes import lower_class

from surface.surface_grip_candidates import Candidate
from surface.surface_grip_context import GripScene, Planned
from surface.surface_grip_cost import Alt, verdict

Key = tuple[int, int]                                 # (voice, line index) of a planned onset
Options = dict[Key, tuple[Candidate, ...]]
Last = tuple[int, int] | None                        # (line index, candidate index, -1 for none)
State = tuple[Last, Last, frozenset[frozenset[Alt]]]  # upper, lower, open obligations
Cost = tuple[int, int, float]                         # W, U, S
_START: State = (None, None, frozenset())


def others(*, scene: GripScene, p: Planned, state: State, joint: dict[int, tuple[int, tuple[int, ...]]],
           options: Options) -> dict[int, tuple[int, ...]]:
    """The other hand's grip tones by its line index: its last decision (while it may sound) and its joint choice."""
    other: int = scene.lower_voice if p.upper else scene.upper_voice
    last: Last = state[0] if other == scene.upper_voice else state[1]
    out: dict[int, tuple[int, ...]] = {}
    if last is not None and last[1] >= 0:
        out[last[0]] = options[(other, last[0])][last[1]].tones
    if other in joint:
        out[joint[other][0]] = joint[other][1]
    return out


def _discharge(obligations: frozenset[frozenset[Alt]], p: Planned, tones: tuple[int, ...],
               ) -> frozenset[frozenset[Alt]] | None:
    """The obligations after *p* is decided with *tones*: an alternative here is met when a tone steps on from its
    pitch (the line note already did not); None when an obligation loses its last alternative."""
    out: set[frozenset[Alt]] = set()
    for ob in obligations:
        here: frozenset[Alt] = frozenset(a for a in ob if (a[0], a[1]) == (p.voice, p.idx))
        if here and any(steps_on_any(nxt=tones, pitch=a[2]) for a in here):
            continue
        if here and not ob - here:
            return None
        out.add(ob - here)
    return frozenset(out)


def _class_term(*, p: Planned, cand: Candidate, last: Last, style: GripStyle, options: Options) -> float:
    """The left hand's class relation to the previous grip of its run, in nats (0 outside a run, for the RH, and for
    the planned target shape, whose whole style cost is 0: ruling D2)."""
    if p.upper or cand.target or last is None or last[1] < 0:
        return 0.0
    kept: bool = lower_class(options[(p.voice, last[0])][last[1]].name) == lower_class(cand.name)
    share: float = style.lower_kept if kept else 1 - style.lower_kept
    return -math.log(share) if share > 0 else math.inf


def _step(*, scene: GripScene, ps: list[Planned], choice: tuple[int, ...], state: State, style: GripStyle,
          options: Options, planned: frozenset[Key]) -> tuple[Cost, State] | None:
    """One event's transition, or None when it breaks a hard rule."""
    joint = {p.voice: (p.idx, options[(p.voice, p.idx)][k].tones if k >= 0 else ()) for p, k in zip(ps, choice)}
    obligations: frozenset[frozenset[Alt]] | None = state[2]
    lasts: dict[int, Last] = {scene.upper_voice: state[0], scene.lower_voice: state[1]}
    w, u, s = 0, 0, 0.0
    for p, k in zip(ps, choice):
        obligations = _discharge(obligations, p, joint[p.voice][1])
        if obligations is None:
            return None
        if k < 0:
            u += 1
            continue
        cand: Candidate = options[(p.voice, p.idx)][k]
        v = verdict(scene=scene, p=p, tones=cand.tones, planned=planned,
                    other_grips=others(scene=scene, p=p, state=state, joint=joint, options=options))
        if v.hard:
            return None
        w, obligations = w + v.warnings, obligations | frozenset(v.obligations)
        s += cand.style + _class_term(p=p, cand=cand, last=lasts[p.voice], style=style, options=options)
    for p, k in zip(ps, choice):
        lasts[p.voice] = (p.idx, k)
    return (w, u, s), (lasts[scene.upper_voice], lasts[scene.lower_voice], obligations)


def search_grips(*, scene: GripScene, options: Options, style: GripStyle) -> list[tuple[Planned, int, State]]:
    """The best complete path: each planned onset with its choice (a candidate index, -1 for none) and the state it was
    decided from, in time order."""
    planned: frozenset[Key] = frozenset((p.voice, p.idx) for p in scene.planned)
    events: list[list[Planned]] = [list(g) for _t, g in groupby(
        scene.planned, key=lambda p: scene.lines[p.voice][p.idx].onset.ticks)]
    layers: list[dict[State, tuple[Cost, State | None, tuple[int, ...]]]] = [{_START: ((0, 0, 0.0), None, ())}]
    for ps in events:
        nxt: dict[State, tuple[Cost, State | None, tuple[int, ...]]] = {}
        for state, (cost, _prev, _ch) in layers[-1].items():
            for choice in product(*(range(-1, len(options[(p.voice, p.idx)])) for p in ps)):
                step = _step(scene=scene, ps=ps, choice=choice, state=state, style=style, options=options,
                             planned=planned)
                if step is None:
                    continue
                total: Cost = (cost[0] + step[0][0], cost[1] + step[0][1], cost[2] + step[0][2])
                if step[1] not in nxt or total < nxt[step[1]][0]:
                    nxt[step[1]] = (total, state, choice)
        layers.append(nxt)
    finals = [(c, s) for s, (c, _p, _ch) in layers[-1].items() if not s[2]]
    assert finals, "the grip search found no complete path; 'none' everywhere is always one -- a transition bug"
    state: State = min(finals, key=lambda f: f[0])[1]
    path: list[tuple[Planned, int, State]] = []
    for ps, layer in zip(reversed(events), reversed(layers[1:])):
        _cost, prev, choice = layer[state]
        path[:0] = [(p, k, prev) for p, k in zip(ps, choice)]
        state = prev
    return path
