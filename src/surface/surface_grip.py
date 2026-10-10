"""The sixth surface family, `grip` (G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S6.5-S6.7): after the
accompaniment, the GRIP TONES each part strikes with its line notes, handed to the tail's grip channel
(`emission.emit.spell_and_emit(grips=)`) apart from the lines, so no line pitch can move.

- `none`: no grip tone (the chordless surface; byte for byte the surface before the family existed).
- `lockstep`: on the planner's grip onsets (`FigurePlan.grips`), the candidates (`surface_grip_candidates`), the left
  hand's targets marked on them (`surface_grip_target`, G3d.2a), searched jointly over both hands (`surface_grip_search`), the chosen grips checked on their emission (`surface_contract.
  assert_grips`) and traced (`L2g`, D003) with each "none" and its reason.
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction

from common.domain import HarmonicGrid, Note, Scoring
from common.domain_surface import GRIP_NONE
from emission.emit import spell_and_emit
from tracer import NULL_TRACER, Tracer

from surface.surface_contract import assert_grips
from surface.surface_grip_candidates import Candidate, candidates
from surface.surface_grip_context import GripScene, Planned, grip_scene
from surface.surface_grip_cost import verdict
from surface.surface_grip_search import Options, State, others, search_grips
from surface.surface_grip_target import with_lower_targets
from surface.surface_types import RawNote, RawVoices, SurfaceFrame


def no_grips(*, lead: list[RawNote], lower: RawVoices, span, frame: SurfaceFrame, grid: HarmonicGrid,
             scoring: Scoring, departure: int | None, tracer: Tracer = NULL_TRACER) -> RawVoices:
    """No grip tone: the chordless surface."""
    return {}


def _none_reason(*, scene: GripScene, p: Planned, state: State, options: Options, dropped: Counter[str],
                 path: dict[tuple[int, int], tuple[int, ...]]) -> str:
    """Why a planned onset was left unstruck: every candidate dropped (the commonest reason), else what the
    best-styled one would have done on the chosen path (a hard rule, a warning), else `joint` (it lost to the path)."""
    cands: tuple[Candidate, ...] = options[(p.voice, p.idx)]
    if not cands:
        return dropped.most_common(1)[0][0] if dropped else "no candidate"
    other: int = scene.lower_voice if p.upper else scene.upper_voice
    joint = {other: (i, tones) for (v, i), tones in path.items() if v == other
             and scene.lines[v][i].onset == scene.lines[p.voice][p.idx].onset}
    best: Candidate = min(cands, key=lambda c: c.style)
    v = verdict(scene=scene, p=p, tones=best.tones, planned=frozenset(options),
                other_grips=others(scene=scene, p=p, state=state, joint=joint, options=options))
    return v.hard or ("warning" if v.warnings else "joint")


def _trace(*, scene: GripScene, span, struck: list[tuple[Planned, Candidate]], nones: list[tuple[Planned, str]],
           targets: Counter[str], tracer: Tracer) -> None:
    def hand(upper: bool) -> str:
        names = Counter(c.name for p, c in struck if p.upper == upper)
        why = Counter(r for p, r in nones if p.upper == upper)
        planned: int = sum(1 for p in scene.planned if p.upper == upper)
        return (f"planned {planned} struck {sum(names.values())} ({', '.join(f'{k} {n}' for k, n in sorted(names.items()))})"
                f", none {sum(why.values())} ({', '.join(f'{k} {n}' for k, n in sorted(why.items()))})")
    last: int = span.start_bar + span.bars - 1
    tracer.trace_decision(f"L2g grips bars {span.start_bar}-{last}: RH {hand(True)}; LH {hand(False)}, targets "
                          f"{targets['targeted']} (chain-kept {targets['kept']}, band-row {targets['band']})")


def lockstep_grips(*, lead: list[RawNote], lower: RawVoices, span, frame: SurfaceFrame, grid: HarmonicGrid,
                   scoring: Scoring, departure: int | None, tracer: Tracer = NULL_TRACER) -> RawVoices:
    """The span's grip tones (module docstring), voice -> (onset, duration, natural, degree) on their line notes."""
    scene: GripScene = grip_scene(lead=lead, lower=lower, span=span, frame=frame, grid=grid, scoring=scoring,
                                  departure=departure)
    style = span.figure_plan.grips.style
    built = {(p.voice, p.idx): candidates(scene=scene, planned=p, style=style, stamp_key=span.from_key)
             for p in scene.planned}
    options, targets = with_lower_targets(scene=scene, options={k: c for k, (c, _d) in built.items()}, style=style)
    path = search_grips(scene=scene, options=options, style=style)
    chosen = {(p.voice, p.idx): options[(p.voice, p.idx)][k].tones for p, k, _s in path if k >= 0}
    grips: RawVoices = {}
    for p, k, _s in (step for step in path if step[1] >= 0):
        line: Note = scene.lines[p.voice][p.idx]
        cand: Candidate = options[(p.voice, p.idx)][k]
        grips.setdefault(p.voice, []).extend(
            (Fraction(line.onset), Fraction(line.duration), n, d) for n, d in zip(cand.naturals, cand.degrees))
    raw: RawVoices = {frame.lead_voice: list(lead), **{v: list(ns) for v, ns in lower.items()}}
    assert_grips(notes=spell_and_emit(raw=raw, harmonic_grid=grid, grips=grips), upper_voice=scene.upper_voice,
                 hands=scene.hands, grid=grid,
                 preview={(v, scene.lines[v][i].onset.ticks): t for (v, i), t in chosen.items()})
    _trace(scene=scene, span=span, tracer=tracer, targets=targets,
           struck=[(p, options[(p.voice, p.idx)][k]) for p, k, _s in path if k >= 0],
           nones=[(p, _none_reason(scene=scene, p=p, state=s, options=options, dropped=built[(p.voice, p.idx)][1],
                                   path=chosen)) for p, k, s in path if k < 0])
    return grips


GRIP: dict[str, object] = {GRIP_NONE: no_grips, "lockstep": lockstep_grips}
