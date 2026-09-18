"""The LEAD REFERENCE: what a following voice ducks against (render_mix spec section 4.3).

The duck is a CONTRAST, not a subtraction. Operator ruling 2026-09-18, from the harpsichord
renders -- *"the follow hand ducks too much"*. Until then each voice's ride stepped to one
authored ``duck.level_db`` and the render edge added the voice's static seat on top
(section 5.3, "the two compose multiplicatively"), so ONE authored number meant as many
audible depths as the consort had seats. On the two-hand harpsichord (right hand seated at
0, left at -3) a single -5 dB duck put the following right hand at -5 and the following LEFT
hand at -8, and the lead<->follow contrast swung between 8 dB and 2 dB depending on which
hand held the material -- the same handoff, heard two different ways.

Here the follow level is derived from whoever is LEADING at that moment:

    ref(t)      = max over the leading voices of (seat + lead.level_db)   -- the foreground
    follow(i,t) = min( seat(i), ref(t) - depth(i) )                       -- never ducks UP
    ride(i,t)   = follow(i,t) - seat(i)                                   -- what VOLENV carries

``ride`` is returned RELATIVE to the voice's seat because the seat is a separate gain stage
at the render edge (the track's VOLPAN against its VOLENV, section 5.2/5.3): returning the
absolute level would count the seat twice. The ``min`` with the voice's own seat is what
keeps an ear-tuned accompaniment seat intact -- a voice already placed behind the soloists
is not pulled forward by a shallower house depth.
"""
from fractions import Fraction

from common.constants import DUCK_DB_MIN

_LeadSpans = dict[int, tuple[tuple[Fraction, Fraction], ...]]
_Runs = dict[int, list[tuple[Fraction, Fraction, float]]]


def _atomic_bounds(lead_spans: _LeadSpans, total: Fraction) -> list[Fraction]:
    """The common refinement of every voice's lead spans: on each interval between two
    consecutive bounds the set of LEADING voices -- and so the reference -- is constant."""
    inner: set[Fraction] = {
        edge for spans in lead_spans.values() for span in spans for edge in span
        if Fraction(0) < edge < total}
    return sorted({Fraction(0), total} | inner)


def _leaders(lead_spans: _LeadSpans, lo: Fraction, hi: Fraction) -> tuple[int, ...]:
    """The voices leading over the whole of ``[lo, hi)`` (the interval is atomic, so a voice
    either covers it entirely or not at all)."""
    return tuple(voice for voice, spans in lead_spans.items()
                 if any(start <= lo and hi <= end for start, end in spans))


def ride_runs(lead_spans: _LeadSpans, *, seats: tuple[float, ...], depths: tuple[float, ...],
              lead_db: float, total: Fraction) -> _Runs:
    """Each voice's ride value (dB, relative to its own seat) over each atomic interval --
    the module docstring's ``ride(i, t)``. The runs tile ``[0, total)`` and are contiguous;
    adjacent equal levels are merged downstream by the ramp builder."""
    bounds: list[Fraction] = _atomic_bounds(lead_spans, total)
    runs: _Runs = {voice: [] for voice in lead_spans}
    for lo, hi in zip(bounds, bounds[1:]):
        leaders: tuple[int, ...] = _leaders(lead_spans, lo, hi)
        assert leaders, (
            f"no voice leads over [{lo}, {hi}) of {total}, so a following voice has nothing to "
            f"duck against; the role at every moment is total by render_mix.md section 4.2 (the "
            f"lead timeline is gapless and a subject statement always leads). Lead spans: "
            f"{ {v: s for v, s in lead_spans.items()} }")
        ref: float = max(seats[voice] + lead_db for voice in leaders)
        for voice in runs:
            runs[voice].append((lo, hi, lead_db if voice in leaders
                                else _follow_ride(ref, seats[voice], depths[voice], voice)))
    return runs


def _follow_ride(ref: float, seat: float, depth: float, voice: int) -> float:
    """One following voice's ride: down to ``depth`` dB under the reference, never up past
    its own seat, and never through the mix floor."""
    ride: float = min(0.0, ref - seat - depth)
    assert ride >= DUCK_DB_MIN, (
        f"voice {voice} ducks {depth} dB under a lead reference of {ref} dB from a seat of "
        f"{seat} dB, a ride of {ride} dB past the mix floor {DUCK_DB_MIN}; lower the voice's "
        f"duck depth, or raise its seat (data/humanisation/balance.yaml, render_mix.md 4.3)")
    return ride
