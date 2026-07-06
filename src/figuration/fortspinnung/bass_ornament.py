"""Vetoes for the ``ornament`` accompaniment mode (bass_engines).

The written lower mordent (main -> step-below -> main) is the BWV 926 living-drone
device, but the low voice must not shadow the lead in parallel perfects (D013,
findings #0122/#0131). Two composed, deterministic vetoes -- no displacement and
no humaniser (the operator's #0131 direction):

- the ENTRY octave (``ornament_entry``): the chord root enters at the octave,
  within the bass register, that does NOT move in parallel with the lead across
  the chord boundary;
- the MORDENT (``mordent_clears_lead``): if the neighbour motion would parallel
  the lead, the caller HOLDS the main note instead -- one attack, the calmer 846
  held bass under the running figure.

Both fall back to the plain mordent when the boundary/lead context is absent
(byte-identical). Pure and deterministic (A005).
"""

from fractions import Fraction

from checker.piece_checker import is_parallel_perfect_pair
from figuration.fortspinnung.answer import lead_sampler
from figuration.fortspinnung.engine_library import RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.scale import step_below
from figuration.fortspinnung.voicing import Spread

MORDENT_NOTE: Fraction = Fraction(1, 16)


def ornament_entry(
    low: int, prev_bass: int | None, prev_lead: int | None, this_lead: int | None,
    pcs: frozenset[int], floor: int, ceil: int,
) -> int:
    """The ornament's entry pitch: a CHORD TONE in the bass register ``[floor,
    ceil]`` (below the figure) that does NOT move in parallel perfects with the
    lead across the chord boundary -- ``prev_bass -> entry`` vs ``prev_lead ->
    this_lead`` (D013). Preference order keeps the drone character: the root at
    its default octave (byte-identical when it clears), then the root an octave
    away, then the nearest OTHER chord tone (a momentary inversion) by least
    motion from ``prev_bass`` -- the boxed register often has no clear root octave,
    so a voice-led inversion is what breaks the parallel. Missing boundary context
    (the first chord, a solo) -> the default root."""
    if prev_bass is None or prev_lead is None or this_lead is None:
        return low
    roots: list[int] = [c for c in (low, low - 12, low + 12) if floor <= c <= ceil]
    others: list[int] = sorted(
        (m for m in range(floor, ceil + 1) if m % 12 in pcs and m not in roots),
        key=lambda m: abs(m - prev_bass))
    for cand in roots + others:
        if not is_parallel_perfect_pair(prev_lead, prev_bass, this_lead, cand):
            return cand
    return low


def mordent_clears_lead(
    low: int, nbr: int, onset: Fraction,
    lead_mids: list[int] | None, lead_durs: list[Fraction] | None,
) -> bool:
    """True if the lower mordent ``low -> nbr -> low`` sounds without moving in
    parallel perfects against the lead (D013, the walking engine's veto): both
    mordent transitions checked, the lead sampled one 1/16 before each bass attack
    vs at it (answer.py's convention). No lead given -> unchecked (True). A
    parallel -> the caller HOLDS the main note instead (one attack, #0131)."""
    if not lead_mids or not lead_durs:
        return True
    at = lead_sampler(lead_mids, lead_durs, onset)
    s: Fraction = MORDENT_NOTE
    return (not is_parallel_perfect_pair(at(onset), low, at(onset + s), nbr)
            and not is_parallel_perfect_pair(at(onset + s), nbr, at(onset + 2 * s), low))


def render_ornament(
    low: int, key_pc: int, mode: str, onset: Fraction, span: Fraction,
    pcs: frozenset[int], reg: RegisterProfile,
    prev_bass: int | None, prev_lead: int | None,
    lead_mids: list[int] | None, lead_durs: list[Fraction] | None,
    spread: Spread | None,
) -> list[PeriodEvent]:
    """The ornament low voice under one chord: the lower mordent (main -> step-
    below -> main) then a sustain, with the entry octave and the mordent each
    vetoed against parallel perfects with the lead (``ornament_entry`` /
    ``mordent_clears_lead``). ``spread`` (the voicing dyad) adds the inner tone
    when it sits above the CHOSEN bass (so the voice-led entry is respected)."""
    assert span >= 3 * MORDENT_NOTE, f"an ornamented pedal needs span >= 3/16, got {span}"
    low = ornament_entry(low, prev_bass, prev_lead, lead_mids[0] if lead_mids else None,
                         pcs, reg.bass_anchor - reg.ladder_half,
                         reg.soprano_anchor - reg.ladder_half - 1)
    nbr: int = step_below(key_pc, mode, low)
    s: Fraction = MORDENT_NOTE
    if mordent_clears_lead(low, nbr, onset, lead_mids, lead_durs):
        events = [PeriodEvent(onset, s, low, 1), PeriodEvent(onset + s, s, nbr, 1),
                  PeriodEvent(onset + 2 * s, span - 2 * s, low, 1)]
    else:
        events = [PeriodEvent(onset, span, low, 1)]   # held main note, no mordent
    if spread is not None and spread.p1 > low:         # the dyad's inner tone survives
        events.append(PeriodEvent(onset, span, spread.p1, 1))
    return events
