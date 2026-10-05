"""The running annotation -- marks (boundaries) and spans (roles), one channel
per ontology layer (annotation.md S5).

**Marks** are point events above a barline: Tonal modulations (`Mod X`, the
change points of the key-area timeline -- carrying the confirming interior CADENCE
`Mod X (approach V/II->V/V)` when a seam pivot resolves there: the W3 seam grade and its
numeral chain, or the bare `Mod X (V/x)` for a pivot no grade touched, `tonal.seam_pivots`) and
cadences (`PAC`/`HC`/`IAC`/`DC`, the last one `(final)`), and Rhetorical span letters and
mid-piece Idiom changes. **Spans** are voice-anchored ranges: the Thematic passage function on
the lead voice and the Textural treatment where a treatment earns a surface
label. Everything is derived read-only from the plan; a label only reports it.
"""

from annotation import vocab
from annotation.model import (
    LAYER_RHETORICAL,
    LAYER_TEXTURAL,
    LAYER_THEMATIC,
    LAYER_TONAL,
    Mark,
    Span,
)
from annotation import tonal
from common.domain import EntrySpec, EpisodeSpec, FormalPlan, Note, ResolvedBrief
from common.domain_formation import Formation

# Imitative treatments that read as an imitative answer rather than a fresh
# statement (definitions.md S"Function Map" / S"Voice Expansion").
_ANSWER_TREATMENTS: frozenset[str] = frozenset({
    "imitation", "dialogue_invert", "imitation_cs",
})


def _passage_function(entry: EntrySpec, index: int, home_key: str) -> str:
    """The Thematic passage function of an entry (Layer 5): the first entry is
    the `subject`; an imitative treatment is an `answer`; an entry away from
    home is `development`; a later home-key entry is a `return`."""
    if index == 0:
        return "subject"
    if entry.treatment in _ANSWER_TREATMENTS:
        return "answer"
    if entry.local_key != home_key:
        return "development"
    return "return"


def _entry_spans(entries: list[EntrySpec], home_key: str, total_bars: int) -> list[Span]:
    spans: list[Span] = []
    for index, entry in enumerate(sorted(entries, key=lambda e: e.bar)):
        end: int = min(entry.bar + max(entry.entry_bars, 1) - 1, total_bars)
        # The part that SOUNDED the subject first (E14, plan_fidelity_spec.md S6): a stretto's recorded lead, which the
        # weave's fixed stretto geometry can move off the planned ``lead_voice`` (R19).
        lead: int = (entry.sounding_parts or (entry.lead_voice,))[0]
        spans.append(Span(
            voice=lead, start_bar=entry.bar, end_bar=end,
            layer=LAYER_THEMATIC, text=_passage_function(entry, index, home_key),
        ))
        surface: str | None = vocab.TREATMENT_SURFACE.get(entry.treatment)
        if surface is not None:
            spans.append(Span(
                voice=lead, start_bar=entry.bar, end_bar=end,
                layer=LAYER_TEXTURAL, text=surface,
            ))
    return spans


def _episode_spans(episodes: list[EpisodeSpec], total_bars: int) -> list[Span]:
    spans: list[Span] = []
    for ep in episodes:
        end: int = min(ep.start_bar + max(ep.bars, 1) - 1, total_bars)
        spans.append(Span(
            voice=ep.lead_voice, start_bar=ep.start_bar, end_bar=end,
            layer=LAYER_THEMATIC, text="episode",
        ))
        # A non-constant fragmentation schedule IS progressive fragmentation
        # (each repetition drops skeleton notes) -- the one episode treatment
        # legible from the plan.
        if len(set(ep.fragmentation_schedule)) > 1:
            spans.append(Span(
                voice=ep.lead_voice, start_bar=ep.start_bar, end_bar=end,
                layer=LAYER_TEXTURAL, text="fragmentation",
            ))
    return spans


def _figuration_spans(plan: FormalPlan, notes: list[Note], formation: Formation) -> list[Span]:
    """A figuration genre states no subject, so its Thematic passage function is
    the Fortspinnungstypus shape read off the surface (Layer 5): the VORDERSATZ
    (the opening fore-statement -- the bars an inner fill voice sounds), the
    FORTSPINNUNG (the spun-out sequence), and the EPILOG (the cadential close, from
    the final cadence's bar). On the THEMATIC LEAD: the first span's owner part
    (`lead_part`, nvoice_parts.md S10.6 item 88), or, on a Form that plans no owner
    schedule (its `lead_part` None, item 35), *formation*'s first part. A plain
    figuration with no fore-statement and no cadence reduces to one `figuration` span."""
    if not plan.figurations:
        return []
    home: str = plan.figurations[0].from_key
    lead: int = formation.first_in_order() if plan.figurations[0].lead_part is None else plan.figurations[0].lead_part
    total: int = plan.total_bars
    # The INNER FILL the Vordersatz is read off: the parts after the first two in part order -- at N=3 that is the
    # foundation. Kept byte-identical and named for what it is (nvoice_parts.md S10.6 item 89): the design gives no
    # part rule, and any other rule moves the canons' engraving; the part rule is KB3's.
    inner: list[int] = [int(n.onset / plan.bar_length) + 1 for n in notes if n.voice >= 2]
    v_end: int = min(max(inner), total) if inner else 0
    # The EPILOG is the cadential close -- the final cadence's bar, or (a tour genre
    # takes zero shared cadences: its close is the tour's own PAC) the final RETURN
    # HOME in the key journey.
    e_start: int = max((c.bar for c in plan.cadences), default=0)
    if not e_start and plan.key_areas and plan.key_areas[-1][1] == home:
        e_start = plan.key_areas[-1][0] if plan.key_areas[-1][0] > v_end + 1 else 0
    spans: list[tuple[int, int, str]] = [
        (1, v_end, "Vordersatz"),
        (v_end + 1, (e_start - 1) if e_start else total, "Fortspinnung"),
        (e_start, total, "Epilog"),
    ]
    spans: list[Span] = [
        Span(voice=lead, start_bar=a, end_bar=b, layer=LAYER_THEMATIC, text=t)
        for a, b, t in spans if 1 <= a <= b <= total
    ]
    return spans or [Span(voice=lead, start_bar=1, end_bar=total,
                          layer=LAYER_THEMATIC, text="figuration")]


def _cadence_marks(plan: FormalPlan) -> list[Mark]:
    if not plan.cadences:
        return []
    final_bar: int = max(c.bar for c in plan.cadences)
    marks: list[Mark] = []
    for cad in plan.cadences:
        suffix: str = " (final)" if cad.bar == final_bar else ""
        marks.append(Mark(bar=cad.bar, layer=LAYER_TONAL, text=cad.cadence_type + suffix))
    return marks


def _span_marks(span_marks: tuple[int, ...], total_bars: int) -> list[Mark]:
    """A span letter above the first bar of each span after the opening
    (the opening span `A` is the baseline). `span_marks` are the bars
    whose closing barline is a span end. A span that ends at the final bar
    has no following span to letter (its close is the piece end, the
    light-heavy barline), so it is skipped -- never a phantom mark one bar past
    the piece (the engravers guard the same case)."""
    marks: list[Mark] = []
    for index, end_bar in enumerate(sorted(span_marks)):
        if end_bar >= total_bars:
            continue
        letter: str = chr(ord("A") + index + 1)
        marks.append(Mark(bar=end_bar + 1, layer=LAYER_RHETORICAL, text=letter))
    return marks


def _idiom_marks(plan: FormalPlan, brief: ResolvedBrief) -> list[Mark]:
    """A mid-piece Idiom change (the sectional Form carries a per-block figure
    family). The baseline idiom is the header's; only a change gets a mark."""
    previous: str | None = brief.idiom
    marks: list[Mark] = []
    for fig in sorted(plan.figurations, key=lambda f: f.start_bar):
        family: str | None = fig.figure_family
        if family is not None and family != previous:
            marks.append(Mark(bar=fig.start_bar, layer=LAYER_RHETORICAL, text=f"Idiom {family}"))
            previous = family
    return marks


def build_marks_spans(
    *,
    plan: FormalPlan,
    brief: ResolvedBrief,
    notes: list[Note],
    span_marks: tuple[int, ...],
    key_areas: tuple[tuple[int, str], ...],
    formation: Formation,
) -> tuple[tuple[Mark, ...], tuple[Span, ...]]:
    """Derive the rehearsal marks and the per-voice spans (S5); *formation* is the piece's (its first part
    carries a figuration genre's Thematic spans where the plan names no owner)."""
    # An interior key arrival confirmed by a seam pivot reads as an interior CADENCE: the `Mod X`
    # mark carries the confirming pivot -- `Mod G (approach V/II->V/V)`, the W3 seam grade and its
    # numeral chain, or the bare `Mod G (V/V)` where no grade touched the seam
    # (interior_cadence_confirmation.md); the validator checks it against the same
    # `tonal.seam_pivots` derivation.
    pivots: dict[int, str] = tonal.seam_pivots(plan.harmonic_grid, plan.bar_length)
    marks: list[Mark] = [
        Mark(bar=bar, layer=LAYER_TONAL,
             text=f"Mod {key} ({pivots[bar]})" if bar in pivots else f"Mod {key}")
        for bar, key in key_areas[1:]                       # [0] is the baseline home key
    ]
    marks.extend(_cadence_marks(plan))
    marks.extend(_span_marks(span_marks, plan.total_bars))
    marks.extend(_idiom_marks(plan, brief))
    # Imitative genres span their subject/answer entries and episodes; a figuration
    # genre states no subject, so its Thematic spans are the Fortspinnungstypus
    # shape read off the surface (S5, the figuration analogue of the entry spans).
    spans: list[Span] = _entry_spans(plan.entries, brief.home_key, plan.total_bars)
    spans.extend(_episode_spans(plan.episodes, plan.total_bars))
    if not plan.entries and not plan.episodes:
        spans.extend(_figuration_spans(plan, notes, formation))
    marks.sort(key=lambda m: (m.bar, m.layer, m.text))
    spans.sort(key=lambda s: (s.voice, s.start_bar, s.layer, s.text))
    return tuple(marks), tuple(spans)
