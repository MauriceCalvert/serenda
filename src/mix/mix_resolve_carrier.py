"""The CARRIER timelines: who leads in a genre whose lead is a figure, not a subject entry
(render_mix spec section 4.1, finding #0483; nvoice_parts.md S80).

``lead_timeline`` reads ``FormalPlan.entries`` -- the most recent subject ENTRY per phrase --
because in the imitative model "who leads" IS "who last stated the subject". A figuration model
publishes no entries at all (``PlanSpans``: the imitative model fills entries and the figuration
models do the reverse), so that timeline collapsed to "voice 0 throughout" for the whole prelude
and praeludium line -- through the carrier swap, whose entire subject is which hand holds
the figure. The balance never handed over; the operator heard it on 2026-09-18, *"when the lh
takes the lead mid-piece it stays ducked"*.

A spun Form plans an OWNER SCHEDULE -- the one statement of which part carries the figure in every
body bar (``planner.device_schedule_owner``, ``prelude_arch``) -- and ``owner_timeline`` reads it
(S80): the parts its spans run their figures on, asserted equal where the texture is planned. The
Forms that publish figurations and plan no owner schedule (the periodic dances, the canons, the solo
line, the chromatic panels) keep ``carrier_timeline``: each span's figure rides its lead part, or the
formation's FIRST part where it names none (handed in by the caller) -- and none of them names one. Both
build the same ``(lo, hi, leader)`` timeline the entry reader produces, so section 4.3's ride is built from
one shape whichever record the plan carries.
``lead_voice`` on the spec is NOT that record -- it is the figuring upper voice and
is pinned to 0 on every device-schedule span.

A timeline must be TOTAL and gapless (section 4.2), so a bar no span or turn covers -- the appended
final cadence, an anacrusis -- holds the leader before it, and a gap before the first takes the
first's (A26: never a default "voice 0").
"""
from fractions import Fraction

from common.domain_owner_schedule import OwnerSchedule
from common.domain_plan_figuration import FigurationSpec


def _bars_of(start_bar: int, bars: int, bar_length: Fraction, total: Fraction) -> tuple[Fraction, Fraction]:
    """Bars ``start_bar .. start_bar + bars - 1`` in whole-notes from the movement's start, clipped to the piece."""
    lo: Fraction = (start_bar - 1) * bar_length
    return max(Fraction(0), min(lo, total)), max(Fraction(0), min(lo + bars * bar_length, total))


def _gapless(spans: list[tuple[Fraction, Fraction, int]], total: Fraction) -> list[tuple[Fraction, Fraction, int]]:
    """The sorted, non-empty *spans* made total and gapless over ``[0, total)``: a gap before the first takes
    its leader; any later gap holds the leader that preceded it."""
    out: list[tuple[Fraction, Fraction, int]] = []
    cursor: Fraction = Fraction(0)
    for lo, hi, leader in spans:
        if lo > cursor:                       # a bar nothing covers holds the leader before it
            out.append((cursor, lo, out[-1][2] if out else leader))
        if hi > cursor:
            out.append((max(lo, cursor), hi, leader))
            cursor = hi
    if cursor < total:
        out.append((cursor, total, out[-1][2]))
    return out


def owner_timeline(owners: OwnerSchedule, *, bar_length: Fraction,
                   total: Fraction) -> list[tuple[Fraction, Fraction, int]]:
    """``(lo, hi, leader)`` over ``[0, total)``, total and gapless, from a spun Form's owner schedule (S80):
    each owner turn's part leads its bars."""
    spans: list[tuple[Fraction, Fraction, int]] = [
        (lo, hi, turn.owner) for turn in owners.turns
        for lo, hi in (_bars_of(turn.start, turn.bars, bar_length, total),) if lo < hi]
    assert spans, (
        f"every owner turn falls outside [0, {total}) of the piece, so no part leads it; the turns start at "
        f"bars {[t.start for t in owners.turns]} of {bar_length} each")
    return _gapless(spans, total)


def carrier_timeline(figurations: list[FigurationSpec], *, bar_length: Fraction, total: Fraction,
                     voice_count: int, first_part: int) -> list[tuple[Fraction, Fraction, int]]:
    """``(lo, hi, leader)`` over ``[0, total)``, total and gapless, from the figuration spans'
    carriers (each span's lead part, the formation's first part where it names none), for a Form that plans no
    owner schedule. *first_part* is the piece formation's first part, ``Formation.first_in_order()``: the carrier
    of a span naming no lead part (nvoice_parts.md item 35); never a literal voice (A26)."""
    assert figurations, "carrier_timeline needs at least one figuration span to read a carrier from"
    parts: range = range(voice_count)
    assert first_part in parts, (
        f"the formation's first part {first_part} is not one of the {voice_count}-voice mix's parts {list(parts)}")
    unseated: list[int] = [s.start_bar for s in figurations if s.lead_part is not None and s.lead_part not in parts]
    assert not unseated, (
        f"the spans at bars {unseated} name a lead part the {voice_count}-voice mix does not seat; a span's lead part "
        f"is one of the piece's parts {list(parts)}")
    spans: list[tuple[Fraction, Fraction, int]] = sorted(
        ((lo, hi, first_part if spec.lead_part is None else spec.lead_part)
         for spec, (lo, hi) in ((s, _bars_of(s.start_bar, s.bars, bar_length, total)) for s in figurations)
         if lo < hi), key=lambda s: s[0])
    assert spans, (
        f"every figuration span falls outside [0, {total}) of the piece, so no carrier covers it; "
        f"the spans start at bars {[s.start_bar for s in figurations]} of {bar_length} each")
    return _gapless(spans, total)
