"""How many bars ONE interior arrival costs the bars around it.

An interior cadence OWNS its bars: `development_tiler.segments_of` stops a segment at one and
resumes after it, so those bars are not available to the development's blocks. Before #0490 every
imitative genre was continuous-flow and the set was empty, which is why nothing had to ask. The
invention now takes CARRIED interior cadences (`carry_interior_cadence`), so the question is live
and exactly one module may answer it -- the journey reservation and the walk's target both read
this, and a second answer would put them back out of step.
"""
from __future__ import annotations

from pathlib import Path

from cadence.cadence_grammar_weight import templates_for_metre
from cadence.cadence_interior_draw import CARRIED_FAMILY
from cadence.cadence_template import load_cadence_template
from common.domain import ResolvedBrief


def interior_arrival_bars(*, brief: ResolvedBrief, templates_path: Path) -> int:
    """The bars an interior key arrival takes out of the span before it, for THIS brief.

    Zero for a continuous-flow genre: `cadence_planner.plan_cadences` builds no interior
    candidates at all, every arrival is a passing modulation, and only the final closes (D017).

    A CARRIED genre draws one member of the carried family per interior arrival
    (`cadence_interior_draw.draw_interior`), each resolving at `arrival - 1` -- so the bar comes off the
    END of the preceding key area, which is the area whose reservation must pay for it. The span
    is read off the templates rather than written here as a number, and the assert holds the
    family to ONE span: a member that declared two bars would silently shorten every area by a
    bar, and the reservation would be wrong with nothing to say so."""
    if brief.continuous_flow:
        return 0
    assert brief.carry_interior_cadence, (
        f"genre {brief.genre!r} is imitative and not continuous-flow, but does not carry its "
        f"interior cadences, so the gesture it draws at an interior arrival -- and the bars that "
        f"gesture takes out of the development -- is not something this reservation can name. "
        f"Set `carry_interior_cadence: true` (the invention's answer, #0490) or make the genre "
        f"continuous-flow; there is no third state the journey reservation knows how to size")
    available: frozenset[str] = templates_for_metre(templates_path, brief.metre)
    offered: list[str] = [name for name in CARRIED_FAMILY if name in available]
    assert offered, (
        f"a carried interior needs one of {list(CARRIED_FAMILY)} for metre "
        f"{brief.metre[0]}/{brief.metre[1]}, and the templates declare none; add the metre to "
        f"data/cadences/templates.yaml")
    spans: set[int] = {
        load_cadence_template(
            templates_path=templates_path, name=name, metre=brief.metre).bars
        for name in offered}
    assert len(spans) == 1, (
        f"the carried interior family declares spans {sorted(spans)} in metre "
        f"{brief.metre[0]}/{brief.metre[1]}: the key-area reservation pays for ONE bar count, so "
        f"the members must agree. Fix data/cadences/templates.yaml")
    return spans.pop()
