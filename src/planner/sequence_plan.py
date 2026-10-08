"""The sequence body's PLAN (docs/Tier3_Design/toccata.md S6q.2): one model carried through the links, planned once.

- **The parts.** A model's lines in register order fill the formation's parts from the top: the lead, the inner parts
  in order, the foundation last. A three-line model therefore rests the FOUNDATION and its lowest line, the exchanged
  figure, rides the last inner part (either hand): Bach's exchanged bass figure climbs past the left hand's range
  (910/2 b68-79, to F#4 and the join's E5), and the hand a part is bound to is its hard range here (`assert_in_range`).
- **The joins.** Written once every link is seated, between two links whose figure lies in the same part
  (`sequence_lines.joined`); at a layout seam the figure changes hands and no join is written.
- **The register.** One octave shift for the section (`sequence_pitch.octave_shift` over every link's notes: the
  path's whole envelope, as Bach seats his section once); then a link that leaves a hand's range is folded WHOLE an
  octave toward it, its voicing kept, and only where no octave of the whole link fits is a part folded alone, traced.
- **The reach.** Every attack's sounding stack must be holdable by the formation's hands (`body_can_hold`); a link
  no octave lets the hands hold refuses, naming the bar.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import ResolvedBrief, Scoring
from common.domain_chordal import Line
from common.domain_sequence import SequenceModel, SequencePlan, SequenceRow
from common.section_parts import SectionParts
from planner.sequence_keys import link_keys
from planner.sequence_link_variation import vary_body
from planner.sequence_lines import joined, link_line
from planner.sequence_path import link_layouts
from planner.sequence_pitch import fold, link_offsets, octave_shift
from playability.playability_body_reach import body_can_hold
from playability.playability_hand_reach import ReachBody, reach_bodies
from realizer.line_steps import hand_range
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

_OCTAVE: int = 12


def model_parts(model: SequenceModel, *, roles: SectionParts) -> tuple[int, ...]:
    """The parts the model's lines take, in the lines' register order (module docstring)."""
    every: tuple[int, ...] = (roles.lead,) + roles.inner + (roles.foundation,)
    n: int = len(model.lines)
    assert 2 <= n <= len(every), f"a model of {n} lines on a formation of {len(every)} parts"
    return every[:n]


def figure_part(model: SequenceModel, *, roles: SectionParts) -> int:
    """The part carrying the model's figure."""
    return model_parts(model, roles=roles)[model.figure]


def _joined(links: list[dict[int, Line]], *, figures: list[int], start_bar: int, bar: Fraction,
            bodies: tuple[ReachBody, ...]) -> list[dict[int, Line]]:
    """Every link's figure joined into the next link's, where the next figure lies in the same part (module
    docstring)."""
    out: list[dict[int, Line]] = [dict(link) for link in links]
    for i in range(len(links) - 1):
        if figures[i] != figures[i + 1]:
            continue
        part: int = figures[i]
        out[i][part] = joined(out[i][part], next_first=links[i + 1][part][0][2], end=(start_bar + i) * bar)
        assert _holdable(out[i], bodies=bodies), f"sequence link {i + 1} (bar {start_bar + i}): the join cannot be held"
    return out


def _holdable(link: dict[int, Line], *, bodies: tuple[ReachBody, ...]) -> bool:
    notes = [n for line in link.values() for n in line]
    for t in sorted({n[0] for n in notes}):
        sounding = tuple(m for o, d, m in notes if o <= t < o + d)
        if not all(body_can_hold(sounding, b.reach) for b in bodies):
            return False
    return True


def _moved(line: Line, *, by: int) -> Line:
    return tuple((o, d, m + by) for o, d, m in line)


def _folded(link: dict[int, Line], *, ranges: dict[int, tuple[int, int]], where: str) -> tuple[dict[int, Line], list[str]]:
    """Each part's line folded into its hand (module docstring), and the folds taken."""
    out: dict[int, Line] = {}
    folds: list[str] = []
    for part, line in link.items():
        pitches = fold([m for _o, _d, m in line], rng=ranges[part])
        assert pitches is not None, f"{where}: part {part}'s line leaves its hand's range {ranges[part]} either way"
        by: int = pitches[0] - line[0][2]
        if by:
            folds.append(f"part {part} {by:+d}")
        out[part] = _moved(line, by=by)
    return out, folds


def _inside(line: Line, rng: tuple[int, int]) -> bool:
    return all(rng[0] <= m <= rng[1] for _o, _d, m in line)


def _fitted(link: dict[int, Line], *, ranges: dict[int, tuple[int, int]], bodies: tuple[ReachBody, ...],
            where: str) -> tuple[dict[int, Line], list[str]]:
    """*link* inside the hands and holdable: whole, or whole an octave away, or a part folded alone (module
    docstring)."""
    for by in (0, _OCTAVE, -_OCTAVE):
        moved = {p: _moved(ln, by=by) for p, ln in link.items()}
        if all(_inside(ln, ranges[p]) for p, ln in moved.items()) and _holdable(moved, bodies=bodies):
            return moved, ([f"link {by:+d}"] if by else [])
    folded, folds = _folded(link, ranges=ranges, where=where)
    assert _holdable(folded, bodies=bodies), f"{where}: the hands cannot hold the link at any octave"
    return folded, folds


def _raw_links(*, row: SequenceRow, keys: tuple[str, ...], layouts: tuple[str, ...], roles: SectionParts,
               start_bar: int, bar: Fraction) -> list[dict[int, Line]]:
    """Every link's lines by part, chained by the path's signed steps from the witness's register (`link_offsets`;
    the last link, home, takes the nearer way), the joins written."""
    links: int = len(keys)
    signs: tuple[int, ...] = tuple(1 if s > 0 else -1 if s < 0 else 0 for s in row.steps[:links - 2]) + (0,)
    at: tuple[int, ...] = link_offsets(keys=keys, signs=signs)
    out: list[dict[int, Line]] = []
    for i, (key, layout) in enumerate(zip(keys, layouts)):
        model: SequenceModel = row.models[layout]
        out.append({p: link_line(model=model, index=j, key=key, shift=at[i], start=(start_bar - 1 + i) * bar)
                    for j, p in enumerate(model_parts(model, roles=roles))})
    return out


def plan_sequence_body(*, row: SequenceRow, links: int, start_bar: int, roles: SectionParts, brief: ResolvedBrief,
                       scoring: Scoring, tracer: Tracer = NULL_TRACER) -> SequencePlan:
    """The body's sequence plan over *links* bars from *start_bar* (module docstring)."""
    bar: Fraction = bar_length(metre=brief.metre)
    keys: tuple[str, ...] = link_keys(row=row, links=links, home=brief.home_key)
    layouts: tuple[str, ...] = link_layouts(row, links=links)
    every: tuple[int, ...] = (roles.lead,) + roles.inner + (roles.foundation,)
    ranges: dict[int, tuple[int, int]] = {p: hand_range(scoring=scoring, voice=p) for p in every}
    figures: list[int] = [figure_part(row.models[lay], roles=roles) for lay in layouts]
    # The links varied and broken where the brief names a restatement slice (toccata_implement.md S4c item 9); "" the
    # model restated whole, as S6q built it.
    raw: list[dict[int, Line]] = vary_body(
        _raw_links(row=row, keys=keys, layouts=layouts, roles=roles, start_bar=start_bar, bar=bar), figures=figures,
        layouts=layouts, slice_name=brief.woven_idioms.restatement_variation, seed=brief.seed, start_bar=start_bar,
        bar=bar, tracer=tracer)
    shift: int = octave_shift(pitches={p: [m for link in raw for _o, _d, m in link.get(p, ())] for p in every},
                              ranges=ranges)
    bodies: tuple[ReachBody, ...] = reach_bodies(scoring)
    lines: dict[int, list] = {p: [] for p in every}
    folded: list[str] = []
    fitted: list[dict[int, Line]] = []
    for i, link in enumerate(raw):
        link, folds = _fitted({p: _moved(ln, by=shift) for p, ln in link.items()}, ranges=ranges, bodies=bodies,
                              where=f"sequence {row.work} link {i + 1} (bar {start_bar + i}, {keys[i]})")
        folded.extend(f"b{start_bar + i} {f}" for f in folds)
        fitted.append(link)
    for link in _joined(fitted, figures=figures, start_bar=start_bar, bar=bar, bodies=bodies):
        for p, ln in link.items():
            lines[p].extend(ln)
    tracer.trace_decision(f"L2s sequence {row.work}: {links} links from bar {start_bar} on {' '.join(keys)}; layouts "
                          f"{' '.join(layouts)}; shift {shift:+d}; folds {', '.join(folded) or 'none'}")
    return SequencePlan(witness=row.work, start_bar=start_bar, keys=keys, layouts=layouts,
                        lines={p: tuple(ln) for p, ln in lines.items()})
