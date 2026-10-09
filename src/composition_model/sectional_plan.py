"""The SECTIONAL Form's plan (docs/Tier3_Design/toccata.md S6d.2, S6h.3): the toccata's sections -- the sweep, the
Adagio's opening (a running line over a struck support), its chordal BODY across the key areas, and the approach where
the top runs into the close -- their harmony, and the plans their realizers read.

1. **Layout** (`composition_model.sectional_layout`): the draws and the sections, one function of the brief.
2. **Roots:** the existing phrased walk (`planner.phrase_plan.plan_phrased_body`) over one VIRTUAL bar per held sweep
   harmony and one per later body bar, its key journey shifted into those bars, so it cuts one key region per area and
   each region's phrases close in its key. Fixed: the line opens on the tonic and its last held harmony is V (the
   landing note -- the leading tone, or V's root -- is its member); the opening's first bar is the hand-over row's
   root; its last two bars are a HALF CLOSE, the final prep's V/V then V (S6i.4, `tail_roots`); the body's last bar is
   the TONIC, unprepped (its bars `authored` for the grid), since the close opens on its own pre-dominant (S6l.10);
   and the bar before each
   key arrival a fifth up sounds the incoming key's V (`voices_seam`, the device schedule's pivot). Everything else is
   walked under the genre's `body_max_root_run`, so adjacent held harmonies differ.
3. **Grid:** `plan_harmonic_grid` keyed by the journey, with the sweep bars `walked` (the half-bar clock holds them),
   the opening's first bar an applied dominant where the hand-over row says so (`secondaries`: 910's V/V), the voiced
   seams' pivots (`pivot_seams`), and each held group's later bars re-stated as its first bar's chord (the critique's
   M4: the quality draw refuses a repeated quality, so a held tonic would otherwise sound i then i7).
4. **Plans** (`composition_model.sectional_sections`): the opening's support, the body's chordal plan, the approach's
   support, and the LANDING TARGET from the opening's first strike.
5. **The close's seat** (`composition_model.sectional_close.seat_close`).

Nothing here renders; `composition_model.sectional` hands each span to its realizer.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.constants import FIGURE_FAMILY_CHORDAL, FIGURE_FAMILY_SEQUENCE
from common.domain import CadenceSpec, FigurationSpec, HarmonicGrid, HarmonicSlot, ResolvedBrief, Scoring
from common.section_parts import section_parts
from composition_model.device_schedule_sounding_roots import tail_roots
from composition_model.sectional_layout import Layout, piece_layout, section_specs
from composition_model.sectional_sections import stamp_plans
from composition_model.sectional_sequence import link_bars
from planner.fixed_roots import FixedRoot
from planner.half_bar_clock import half_bar_clock
from planner.harmonic_grammar import OPEN_CLOSE
from planner.harmonic_planner import plan_harmonic_grid
from planner.harmonic_planner_dominant import takes_dominant_prep
from planner.harmonic_planner_seam import voices_seam
from planner.key_planner import dominant, key_at_bar
from planner.phrase_plan import plan_phrased_body
from planner.plan_invariants import validate_figuration_invariants
from planner.quality_source import quality_context
from planner.sequence_keys import author_links, link_keys
from planner.sequence_path import link_degrees
from rng import RngSource
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

_TONIC, _DOMINANT = 1, 5
_PIVOT_ROOT: int = 2            # V of the incoming key a fifth up: the outgoing key's supertonic
_V_OF_V: str = "V/V"


def held_groups(*, bars: int, spans: int) -> tuple[int, ...]:
    """The sweep's bars split into its held harmonies: `spans` clamped to [2, bars] near-equal groups, the longer
    first."""
    h: int = min(max(spans, 2), bars)
    base, extra = divmod(bars, h)
    return tuple(base + (1 if i < extra else 0) for i in range(h))


def _pivots(*, layout: Layout, offset: int, owned: set[int]) -> dict[int, FixedRoot]:
    """Virtual bar -> V of the incoming key, on the bar before each voiced key arrival (module docstring item 2)."""
    out: dict[int, FixedRoot] = {}
    for arrival, incoming in layout.journey[1:]:
        outgoing: str = key_at_bar(key_journey=layout.journey, bar=arrival - 1)
        if arrival - 1 - offset not in owned and voices_seam(
                from_key=outgoing, incoming=incoming, outgoing_family=FIGURE_FAMILY_CHORDAL,
                arrival_owned=arrival - offset in owned):
            out[arrival - 1 - offset] = FixedRoot(key=outgoing, degree=_PIVOT_ROOT)
    return out


def _roots(*, brief: ResolvedBrief, layout: Layout, groups: tuple[int, ...], cadences: list[CadenceSpec],
           content_rng: RngSource, tracer: Tracer) -> tuple[int, ...]:
    """One root degree per REAL body bar, walked over the virtual bars (module docstring item 2). A SEQUENCE body's
    links are not the walk's (S6q.2): their roots are the path's degrees, spliced in after the walk, which runs over
    the opening and the approach alone (the links' grid is re-slotted by `author_links` in any case)."""
    home: str = brief.home_key
    h: int = len(groups)
    offset: int = layout.sweep.bars - h         # real bar = virtual bar + offset, past the sweep
    spliced: tuple[int, ...] = () if layout.sequence is None else link_degrees(layout.sequence, links=layout.links,
                                                                              home=home)
    virtual: int = layout.body_bars - offset - len(spliced)
    journey: list[tuple[int, str]] = [(1, home)] + [(b - offset, k) for b, k in layout.journey[1:]]
    final: CadenceSpec = max(cadences, key=lambda c: c.bar)
    # The body ends on the TONIC (S6l.10): the close drawn from Bach's finals opens on its own pre-dominant, so the
    # final prep's V/V then V before it sounded V -> iv, the retrogression #0053 guards by template name (a retrieved
    # final has none). Bob: a BLOCKER on Gm/1005 b25-26, a FLAW on Dm/1002 b26-27.
    fixed: dict[int, FixedRoot] = {virtual: FixedRoot(key=final.local_key, degree=_TONIC)}
    # The opening phrase ends on a HALF CLOSE (S6i.4): its last two bars sound the final prep's V/V then V, the harmony
    # T1 built and verified its opening's inner parts on (910 closes its opening phrase HC at b23, 911 at b11).
    fixed.update(tail_roots(last=h + layout.opening.bars, final=final, home=home, key_journey=journey, gather=None))
    # A FAST section opens on the tonic the opening's half close resolves to (911/1 b5, 913/1 b7-9: the tonic struck;
    # the critique's M3) and ends the same way as the opening, on the half close before the arioso (toccata.md S6s.2
    # item 3: 911/1 b11, 913/1 b15).
    if layout.slow_start is not None:
        fixed.update({layout.body_start - offset: FixedRoot(key=home, degree=_TONIC),
                      **tail_roots(last=layout.slow_start - 1 - offset, final=final, home=home, key_journey=journey,
                                   gather=None)})
    opening: dict[int, FixedRoot] = {1: FixedRoot(key=home, degree=_TONIC), h: FixedRoot(key=home, degree=_DOMINANT),
                                     h + 1: FixedRoot(key=home, degree=layout.sweep.next_root_degree)}
    pivots: dict[int, FixedRoot] = _pivots(layout=layout, offset=offset, owned=set(fixed))
    assert not set(opening) & set(fixed) and not set(pivots) & (set(fixed) | set(opening)), (
        f"the fixed roots collide: opening {sorted(opening)}, tail {sorted(fixed)}, pivots {sorted(pivots)}")
    fixed.update(opening)
    fixed.update(pivots)
    roots, phrases = plan_phrased_body(
        start_bar=1, bars=virtual, key_journey=journey, rng=content_rng, terminal_close=OPEN_CLOSE,
        max_root_run=brief.body_max_root_run, fixed=fixed)
    for p in phrases:
        tracer.trace_decision(f"L2h Phrase (virtual bars {p.start_bar}-{p.start_bar + p.bars - 1}): {p.key} "
                              f"close {p.close_name} {p.close}")
    held: list[int] = [roots[g] for g, n in enumerate(groups) for _ in range(n)]
    cut: int = h + layout.opening.bars
    return tuple(held) + tuple(roots[h:cut]) + spliced + tuple(roots[cut:])


def _secondaries(*, layout: Layout, cadences: list[CadenceSpec], home: str) -> dict[int, tuple[str, str]] | None:
    """The applied dominants the plan places (`plan_harmonic_grid`'s `secondaries`): the opening's first bar where the
    hand-over row says so (910's V/V), and the V/V of the opening's half close (S6i.4) where the final prep has one --
    no dominant-prep pass reaches a bar inside the body, so the plan states it."""
    out: dict[int, tuple[str, str]] = {}
    if layout.sweep.next_applied:
        out[layout.sweep.bars + 1] = (dominant(home), _V_OF_V)
    if takes_dominant_prep(cadence=max(cadences, key=lambda c: c.bar)):   # and a FAST section's (S6s.2 item 3)
        out.update({b - 2: (dominant(home), _V_OF_V) for b in (layout.body_start, layout.slow_start) if b is not None})
    return out or None


def _hold_groups(*, grid: HarmonicGrid, groups: tuple[int, ...], bar: Fraction) -> HarmonicGrid:
    """Each held group's later bars re-stated as its first bar's chord (one harmony held, not re-drawn)."""
    out: list[HarmonicSlot] = list(grid.slots)
    first_bar: int = 1
    for n in groups:
        head: HarmonicSlot = next(s for s in out if s.start == (first_bar - 1) * bar)
        for i, s in enumerate(out):
            if (first_bar - 1) * bar < s.start < (first_bar - 1 + n) * bar:
                out[i] = replace(s, local_key=head.local_key, function=head.function, numeral=head.numeral,
                                 root_pc=head.root_pc, chord_pcs=head.chord_pcs,
                                 raised_natural_pcs=head.raised_natural_pcs)
        first_bar += n
    return HarmonicGrid(slots=tuple(out))


def _keys_agree(*, specs: list[FigurationSpec], grid: HarmonicGrid, bar: Fraction) -> None:
    """Every span's slots carry its `from_key`: the grid keys a slot from the journey, never from the span (critique
    14), so the two are asserted to agree."""
    for f in specs:
        if f.figure_family == FIGURE_FAMILY_SEQUENCE:
            continue        # its slots carry the links' own keys (`author_links`, S6q.2)
        start, end = (f.start_bar - 1) * bar, (f.start_bar - 1 + f.bars) * bar
        keys = {s.local_key for s in grid.slots if start <= s.start < end}
        assert keys <= {f.from_key}, (
            f"the {f.figure_family} span at bar {f.start_bar} is in {f.from_key} but its slots in {sorted(keys)}")


def build_sections(
    *, brief: ResolvedBrief, scoring: Scoring, cadences: list[CadenceSpec], key_journey: list[tuple[int, str]],
    total_bars: int, content_rng: RngSource, tracer: Tracer = NULL_TRACER,
) -> tuple[list[FigurationSpec], HarmonicGrid]:
    """The section spans, stamped with their plans, and the grid over the whole piece."""
    roles = section_parts(scoring=scoring)
    layout: Layout = piece_layout(brief=brief)
    body: int = min(c.bar - c.bars for c in cadences)
    assert body == layout.body_bars and key_journey == layout.journey, (
        f"the spine planned a body of {body} bars in {key_journey}; the layout takes {layout.body_bars} in "
        f"{layout.journey}: the spine was planned from another draw")
    home: str = brief.home_key
    bar: Fraction = bar_length(metre=brief.metre)
    groups: tuple[int, ...] = held_groups(bars=layout.sweep.bars, spans=layout.sweep.harmony_spans)
    roots = _roots(brief=brief, layout=layout, groups=groups, cadences=cadences, content_rng=content_rng,
                   tracer=tracer)
    specs: list[FigurationSpec] = section_specs(layout=layout, roots=roots, home=home, lead=roles.lead)
    validate_figuration_invariants(figurations=specs, cadences=cadences, total_bars=total_bars)
    links: frozenset[int] = (frozenset() if layout.sequence is None
                             else link_bars(start_bar=layout.body_start, links=layout.links))
    grid: HarmonicGrid = plan_harmonic_grid(
        key_journey=key_journey, cadences=cadences, entries=[], episodes=[], total_bars=total_bars,
        metre=brief.metre, figurations=specs, tracer=tracer, applied_dominants=False, pivot_seams=True,
        quality=quality_context(seed=brief.seed, raised_sixth_rises=True),   # S6l.11
        clock=half_bar_clock(harmonic_rhythm=brief.harmonic_rhythm, seed=brief.seed),
        secondaries=_secondaries(layout=layout, cadences=cadences, home=home),
        authored=frozenset({layout.body_bars - 1, layout.body_bars}) | links,   # no prep over the tonic tail (S6l.10)
        walked=frozenset(range(1, layout.sweep.bars + 1)) | links)     # the links are re-slotted below (S6q.2)
    grid = _hold_groups(grid=grid, groups=groups, bar=bar)
    if layout.sequence is not None:
        grid = author_links(grid=grid, start_bar=layout.body_start, bar=bar,
                            keys=link_keys(row=layout.sequence, links=layout.links, home=home))
    _keys_agree(specs=specs, grid=grid, bar=bar)
    tracer.trace_decision(
        f"L2s sections: sweep bars 1-{layout.sweep.bars} ({layout.sweep.witness}, held {groups}), opening "
        f"({layout.opening.witness}), body ({layout.row.work}: "
        f"{' '.join(f'{a.key}x{a.bars}' for a in layout.areas)}"
        f"{'' if layout.sequence is None else ', sequence ' + layout.sequence.work}), approach "
        f"{'in ' + str(layout.approach) if layout.approach is not None else 'none'}")
    return stamp_plans(specs=specs, layout=layout, groups=groups, roles=roles, grid=grid, brief=brief,
                       scoring=scoring, tracer=tracer), grid
