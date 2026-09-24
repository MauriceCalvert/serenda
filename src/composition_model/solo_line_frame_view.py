# Degree convention: 1-based (tonic=1, leading tone=7)

"""A frame draw's ARCHITECTURE in a key, as the harmonic walk reads it (`docs/Tier3_Design/violin_prelude.md`
S11.2, S11.6).

The sections of a draw laid end to end give every span the walk chain reads, reusing the plan parts the
cello's plan is built from (`PlanBars`, `PlanPhase`, `PlanRegion`, `PlanPedal`):

  * the ARCH and the PHASES, one span per section -- the arrival's arch span is the walk's `close`, whose
    first bar is the final cadence and whose bar before is V (`solo_line_walk_anchors`);
  * the KEY REGIONS: a section that `opens` one starts it and it runs to the next opener. Its label is the
    frame's `home` or `departure` key for the draw's mode, and the concrete keys are the resolver's own
    (`resolve_journey`), so a sharp home spells its departure sharp;
  * the PEDALS: sections naming one pedal in a row are one run, re-struck on its degree in its region's
    key; exactly one run is the dominant BLOCK (its first bar is V);
  * the PHASE DEGREES: a section that `keeps` a degree holds every bar to it (the head, the return, the
    final bar keep I).

The view comes back UNCONDITIONED -- no `admits`, `guarded` or `plain` -- because those depend on where
the placement puts the pins (`solo_line_frame_keys`).
"""
from __future__ import annotations

from itertools import groupby

from common.domain_frame import FrameDraw, FrameWalkView
from common.domain_frame_rules import REGIONS, FrameRules, FrameSection
from common.domain_model_parts import PlanBars, PlanPedal, PlanPhase, PlanRegion
from composition_model.solo_line_walk_anchors import NUMERALS, natural_scale
from planner.key_journey_resolver import resolve_journey
from theory.harmony_scale import parse_key

Span = tuple[FrameSection, int, int]          # a section and its first and last bar
_PIVOT = ("pivot",)                           # every region after the first is entered through a pivot bar


def section_spans(*, draw: FrameDraw, rules: FrameRules) -> tuple[Span, ...]:
    """The draw's sections laid end to end from bar 1."""
    by_role = {section.role: section for section in rules.sections}
    assert all(role in by_role for role, _bars in draw.roles), (
        f"{draw.slice_name} seed {draw.seed}: roles {[r for r, _b in draw.roles]} name a section the frame "
        f"rules do not hold ({sorted(by_role)})")
    spans, first = [], 1
    for role, bars in draw.roles:
        spans.append((by_role[role], first, first + bars - 1))
        first += bars
    return tuple(spans)


def frame_view(*, draw: FrameDraw, rules: FrameRules, home_key: str, spans: tuple[Span, ...]) -> FrameWalkView:
    """The unconditioned walk view of the draw's `spans` in `home_key`."""
    regions = _regions(rules=rules, mode=draw.mode, home_key=home_key, spans=spans)
    pedals = _pedals(spans=spans, regions=regions)
    blocks = [index for index, pedal in enumerate(pedals) if pedal.block]
    assert len(blocks) == 1, (
        f"{draw.slice_name}: a frame holds exactly one dominant block pedal, got {len(blocks)} in {pedals}")
    return FrameWalkView(
        model=f"{draw.slice_name} seed {draw.seed}", metre=draw.metre, bars=draw.bars, home_key=home_key,
        arch=tuple(PlanBars(name=s.arch, first_bar=a, last_bar=b) for s, a, b in spans),
        phases=tuple(PlanPhase(name=s.role, first_bar=a, last_bar=b, arch=(s.arch,)) for s, a, b in spans),
        regions=regions, pedals=pedals, block=blocks[0], devices=(),
        phase_degrees=tuple((s.arch, (s.keeps,)) for s, _a, _b in spans if s.keeps is not None),
        admits={}, guarded=frozenset(), plain=frozenset())


def region_labels(*, draw: FrameDraw, rules: FrameRules) -> list[str]:
    """The draw's key itinerary, one resolver label per region in order (`I V I`, `i III i`): what the
    resolver turns into the piece's key path at resolve time, before any key exists."""
    return [label for _first, label in _openers(rules=rules, mode=draw.mode,
                                                spans=section_spans(draw=draw, rules=rules))]


def _openers(*, rules: FrameRules, mode: str, spans: tuple[Span, ...]) -> list[tuple[int, str]]:
    """(first bar, label) of each section that opens a key region."""
    labels_of = dict(zip(REGIONS, (rules.home, rules.departure)))
    return [(first, labels_of[s.opens][mode]) for s, first, _last in spans if s.opens is not None]


def _regions(*, rules: FrameRules, mode: str, home_key: str, spans: tuple[Span, ...]) -> tuple[PlanRegion, ...]:
    """One region per opening section, in the key its label resolves to from `home_key`."""
    openers = _openers(rules=rules, mode=mode, spans=spans)
    keys = resolve_journey(home_key=home_key, journey=[label for _first, label in openers])
    ends = [first for first, _label in openers] + [spans[-1][2] + 1]
    return tuple(PlanRegion(degree=label, key=key, first_bar=first, last_bar=following - 1,
                            entry=() if index == 0 else _PIVOT)
                 for index, ((first, label), key, following) in enumerate(zip(openers, keys, ends[1:])))


def _pedals(*, spans: tuple[Span, ...], regions: tuple[PlanRegion, ...]) -> tuple[PlanPedal, ...]:
    """One run per consecutive stretch of sections naming the same pedal."""
    out = []
    for pedal, group in groupby(spans, key=lambda span: span[0].pedal):
        run = list(group)
        first, last = run[0][1], run[-1][2]
        if pedal is None:
            continue
        key = next(r.key for r in regions if r.first_bar <= first <= r.last_bar)
        out.append(PlanPedal(degree=pedal.degree, pitch_class=natural_scale(parse_key(key))[NUMERALS.index(
            pedal.degree)], model_midi=0, first_bar=first, last_bar=last, changes_harmony=pedal.changes_harmony,
            block=pedal.block, holds_apex=pedal.holds_apex))
    return tuple(out)
