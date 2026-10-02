"""The CHAINS of known successors, solved last-first (stage M1w, the design C3's S3; figure_memory.md S4.2).

A dialogue span's close reads its part's next planned note when it is KNOWN before the close is solved. At a carrier
swap or a same-part continuation into an unpinned first onset (`spun_line_ahead.CHAIN_LINKS`) the successor must be
solved first, so over each maximal chain of adjacent dialogue spans linked that way the spans are solved LAST-FIRST:
the chain's last span first, each predecessor's close then reading its successor's solved first note. The chain's
first span reads its own seeds (`span_seeds`); every later span is solved unseeded (S13.8's reset, general inside a
chain). G then walks every span in time order with its real seeds, the solved note first (`bind_solved`).

A leaping-bass span under a drawn bar is solved alone (no chain: its close is open).
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import replace
from fractions import Fraction
from functools import partial

from common.constants_figuration import FIGURE_FAMILY_DIALOGUE
from common.domain import FigurationSpec, FormalPlan, Scoring
from planner.phrase_breath_line import BreathAdapter
from planner.spun_line_ahead import CHAIN_LINKS, successor_kind
from planner.line_kernel_predicates import apex
from planner.spun_line_bass import bass_order
from planner.spun_line_facts import ROW_WEAK, row_of
from planner.spun_line_peer import solved_order
from planner.spun_line_problem import Known, Solved, solve
from planner.spun_line_span import SpanLine, Sounded
from realizer.seam_carry import SeamCarry, empty_carry


def chain_of(*, ordered: Sequence[FigurationSpec], k: int, plan: FormalPlan, scoring: Scoring, metre: tuple[int, int],
             sounded: Sounded, walk: BreathAdapter) -> list[int]:
    """The indices of the maximal chain starting at dialogue span *k* (module docstring)."""
    chain: list[int] = [k]
    while chain[-1] + 1 < len(ordered) and successor_kind(
            spec=ordered[chain[-1]], nxt=ordered[chain[-1] + 1], plan=plan, scoring=scoring, metre=metre,
            sounded=sounded, walk=walk) in CHAIN_LINKS:
        chain.append(chain[-1] + 1)
    return chain


def solve_chain(*, ordered: Sequence[FigurationSpec], k: int, plan: FormalPlan, scoring: Scoring,
                metre: tuple[int, int], sounded: Sounded, seeds: SeamCarry, walk: BreathAdapter,
                planned: Mapping[int, Mapping[int, int]]) -> dict[int, Solved]:
    """Every span of the chain starting at *k*, solved last-first, by start bar (module docstring)."""
    ctx = {"plan": plan, "scoring": scoring, "metre": metre, "sounded": sounded, "walk": walk}
    chain: list[int] = chain_of(ordered=ordered, k=k, **ctx)
    out: dict[int, Solved] = {}
    after: Solved | None = None
    for ci in reversed(chain):
        spec, nxt = ordered[ci], ordered[ci + 1] if ci + 1 < len(ordered) else None
        known: Known | None = None
        if after is not None:
            known = Known(kind=successor_kind(spec=spec, nxt=nxt, **ctx), first=after.first)
        after = solve(spec=spec, nxt=nxt, seeds=seeds if ci == k else empty_carry(voice_count=plan.voice_count),
                      known=known, seeded=ci == k, planned_next=planned.get(spec.start_bar), **ctx)
        out[spec.start_bar] = after
    return out


def solve_alone(*, spec: FigurationSpec, plan: FormalPlan, scoring: Scoring, metre: tuple[int, int],
                sounded: Sounded, seeds: SeamCarry, walk: BreathAdapter) -> Solved:
    """A drawn leaping bass's span, solved alone (its close open)."""
    return solve(spec=spec, nxt=None, plan=plan, scoring=scoring, metre=metre, sounded=sounded, seeds=seeds,
                 walk=walk, known=None, seeded=True, planned_next=None)


def bind_solved(*, walk: BreathAdapter, spec: FigurationSpec, solved: Solved, plan: FormalPlan) -> BreathAdapter:
    """*walk* with its order the solved note first: the peer's (`solved_order`) or the drawn bass's (`bass_order`)."""
    if spec.figure_family == FIGURE_FAMILY_DIALOGUE:
        return replace(walk, order=partial(solved_order, picks=solved.picks, frame=plan.register_frame))
    return replace(walk, order=partial(bass_order, picks=solved.picks))


def _apexes(line: SpanLine) -> frozenset[Fraction]:
    """G's window apex per window of *line* (`line_kernel_predicates.apex`: three notes or more), by onset."""
    out: set[Fraction] = set()
    for notes in line.notes.values():
        ordered = sorted(notes)
        peak = apex([m for _o, _d, m, _g in ordered])
        if peak is not None:
            out.add(ordered[peak[0]][0])
    return frozenset(out)


def mark_solved(*, line: SpanLine) -> SpanLine:
    """*line*'s layers marked for L's solved-line units (`line_kernel_part_units`): a fill onset's chord tones and
    figure note (`licence`), and -- on the peer -- G's window apex (`apex_leap`)."""
    tops: frozenset[Fraction] = _apexes(line) if line.family == FIGURE_FAMILY_DIALOGUE else frozenset()
    layers = tuple(replace(lay, place=replace(
        lay.place, apex=lay.place.onset in tops,
        fill=(lay.onset.window.chord.chord_pcs, lay.onset.fig_midi) if row_of(lay.onset) == ROW_WEAK else None))
        for lay in line.layers)
    return replace(line, layers=layers)
