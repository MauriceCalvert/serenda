"""The CARRIER timeline: who leads in a genre whose lead is a figure, not a subject entry
(render_mix spec section 4.1, finding #0483).

``lead_timeline`` reads ``FormalPlan.entries`` -- the most recent subject ENTRY per phrase --
because in the imitative model "who leads" IS "who last stated the subject". A figuration model
publishes no entries at all (``PlanSpans``: the imitative model fills entries and the figuration
models do the reverse), so that timeline collapsed to "voice 0 throughout" for the whole prelude
and toccata-prelude line -- through the carrier swap, whose entire subject is which hand holds
the figure. The balance never handed over; the operator heard it on 2026-09-18, *"when the lh
takes the lead mid-piece it stays ducked"*.

The record was always there: each ``FigurationSpec`` carries the ``lead_role`` its device
was handed by the owner schedule (``planner.device_schedule_owner``), ``soprano`` or ``bass``. This module
turns those spans into the same ``(lo, hi, leader)`` timeline the entry reader produces, so
section 4.3's ride is built from one shape whichever record the plan carries. ``lead_voice`` on
the spec is NOT that record -- it is the figuring upper voice and is pinned to 0 on every
device-schedule span.

The timeline must be TOTAL and gapless (section 4.2), so a bar no figuration covers -- the
appended final cadence, an anacrusis -- holds the carrier of the span before it.
"""
from fractions import Fraction

from common.domain_plan_figuration import FigurationSpec
from common.voice_layout import VoiceLayout, dense

_SOPRANO: str = "soprano"


def _leader(role: str, layout: VoiceLayout) -> int:
    """The voice index a carrier ROLE names: the soprano seat, or the REGISTER bass."""
    return layout.top if role == _SOPRANO else layout.bass


def _span_of(spec: FigurationSpec, bar_length: Fraction, total: Fraction) -> tuple[Fraction, Fraction]:
    """The spec's span in whole-notes from the movement's start, clipped to the piece."""
    lo: Fraction = (spec.start_bar - 1) * bar_length
    return max(Fraction(0), min(lo, total)), max(Fraction(0), min(lo + spec.bars * bar_length, total))


def carrier_timeline(figurations: list[FigurationSpec], *, bar_length: Fraction, total: Fraction,
                     voice_count: int) -> list[tuple[Fraction, Fraction, int]]:
    """``(lo, hi, leader)`` over ``[0, total)``, total and gapless, from the figuration spans'
    carrier roles. A gap before the first span takes the first span's carrier; any later gap
    holds the carrier that preceded it."""
    assert figurations, "carrier_timeline needs at least one figuration span to read a carrier from"
    layout: VoiceLayout = dense(voice_count=voice_count)
    spans: list[tuple[Fraction, Fraction, int]] = sorted(
        ((lo, hi, _leader(spec.lead_role, layout))
         for spec, (lo, hi) in ((s, _span_of(s, bar_length, total)) for s in figurations)
         if lo < hi), key=lambda s: s[0])
    assert spans, (
        f"every figuration span falls outside [0, {total}) of the piece, so no carrier covers it; "
        f"the spans start at bars {[s.start_bar for s in figurations]} of {bar_length} each")
    out: list[tuple[Fraction, Fraction, int]] = []
    cursor: Fraction = Fraction(0)
    for lo, hi, leader in spans:
        if lo > cursor:                       # a bar no span covers holds the carrier before it
            out.append((cursor, lo, out[-1][2] if out else leader))
        if hi > cursor:
            out.append((max(lo, cursor), hi, leader))
            cursor = hi
    if cursor < total:
        out.append((cursor, total, out[-1][2]))
    return out
