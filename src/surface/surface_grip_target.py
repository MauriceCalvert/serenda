"""The left hand's TARGET shapes over a span's grip candidates (G3d.2a, `docs/Tier3_Design/scarlatti_grips/
design_g3d2.md` S2.2; ruling D2 restated): marked after the candidates are built and before the search, so the
candidate SET and every cost are the candidates' own and only the target's style becomes 0.

The planned left-hand onsets are walked in time order. At each, the bass's ROLE in the slot chord (the one role
reading, `surface_grip_candidates.line_role`) and its BAND select the cell its target is drawn from
(`GripStyle.lower_cell`: the role x band row, the band row when the role cell is sparse), and:

1. the CLASS CHAIN: when the previous left-hand line note was the previous planned onset of the span and carried a
   target of class c, the planner's keep uniform is below c's chance-corrected persistence k_c, and a surviving
   candidate of class c holds at least `KEEP_FLOOR` of the cell, that survivor is the target (the previous shape
   itself when it qualifies) -- a class is kept only where Scarlatti's own cell admits the kept shape;
2. else the planner's target uniform through the cell over the surviving shapes (`GripStyle.lower_target`); "" (no
   target) when the cell measures none of them.

Deterministic in the plan's uniforms (A005), and path-independent: it reads targets, never the search's choices.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import replace

from common.domain_grip_plan import KEEP_FLOOR, GripStyle
from common.grip_classes import band, lower_class
from theory.grid_harmony import slot_at

from surface.surface_grip_candidates import Candidate, line_role
from surface.surface_grip_context import GripScene, Planned
from surface.surface_grip_search import Options

_PCS: int = 12


def _kept(*, prev: str, p: Planned, legal: tuple[str, ...], cell: dict[str, int], keep: dict[str, float]) -> str:
    """The chain's target at *p* after the previous target *prev* ("" when the chain does not keep its class)."""
    total: int = sum(cell.values())
    same: list[str] = [s for s in legal if lower_class(s) == lower_class(prev) and cell.get(s, 0) > 0
                       and cell[s] / total >= KEEP_FLOOR]
    if not same or p.keep >= keep[lower_class(prev)]:
        return ""
    return prev if prev in same else same[0]


def with_lower_targets(*, scene: GripScene, options: Options, style: GripStyle) -> tuple[Options, Counter[str]]:
    """*options* with each left-hand planned onset's target marked (style 0, `target`), and the counts traced: onsets
    `targeted`, targets `kept` by the chain, onsets whose cell was the `band` row."""
    out: Options = dict(options)
    counts: Counter[str] = Counter()
    keep: dict[str, float] = dict(style.class_keep)
    prev: tuple[int, str] = (-2, "")
    for p in (q for q in scene.planned if not q.upper):
        assert p.u is not None and p.keep is not None, (
            f"left-hand grip at line index {p.idx} carries no target or keep uniform: the grip plan draws one of each "
            f"per left-hand grip onset (GripPlan.lower_u, lower_keep)")
        line = scene.lines[p.voice][p.idx]
        role: str = line_role(pc=line.pitch % _PCS, slot=slot_at(grid=scene.grid, onset=line.onset))
        cands: tuple[Candidate, ...] = options[(p.voice, p.idx)]
        legal: tuple[str, ...] = tuple(c.name for c in cands)
        cell: dict[str, int] = style.lower_cell(role=role, band=band(line.pitch))
        chained: str = _kept(prev=prev[1], p=p, legal=legal, cell=cell, keep=keep) if (
            prev[0] == p.idx - 1 and prev[1]) else ""
        target: str = chained or style.lower_target(role=role, band=band(line.pitch), u=p.u, legal=legal)
        out[(p.voice, p.idx)] = tuple(replace(c, style=0.0, target=True) if c.name == target else c for c in cands)
        counts.update(targeted=bool(target), kept=bool(chained), band=style.sparse(role=role, band=band(line.pitch)))
        prev = (p.idx, target)
    return out, counts
