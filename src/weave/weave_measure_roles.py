# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Role correlates of the woven texture: lead rotation, subject-bearer, support hold-share.

These are the sec 1.2/1.3/1.4 structural correlates (role stability, dynamic prominence, support
rotation): how often the busiest voice changes (a passed turn, not a flicker), which voice bears
the subject each bar and for how long a span, and which voice holds while the others weave. They
are diagnostics, never a gate (the perceptual gate is the ear).
"""
from fractions import Fraction

from weave.weave_note import Placed


def _bar_count(placed: list[Placed], bar: Fraction) -> int:
    end: Fraction = max(p.off for p in placed)
    return int(end / bar) + (0 if end % bar == 0 else 1)


def _sounding(placed: list[Placed], voice: int, t: Fraction) -> Placed | None:
    for p in placed:
        if p.voice == voice and p.onset <= t < p.off:
            return p
    return None


def busiest_switch_per_bar(placed: list[Placed], n_voices: int, bar: Fraction) -> float:
    """The fraction of bar boundaries at which the busiest voice (most onsets that bar) changes
    -- the lead rotation rate (mined target ~0.5)."""
    bars: int = _bar_count(placed, bar)
    leads: list[int | None] = []
    prev: int | None = None
    for b in range(bars):
        lo, hi = b * bar, (b + 1) * bar
        counts = {v: sum(1 for p in placed if p.voice == v and lo <= p.onset < hi)
                  for v in range(n_voices)}
        best: int = max(counts.values())
        cand = [v for v, c in counts.items() if c == best]
        lead = prev if prev in cand else cand[0]
        leads.append(lead if best > 0 else None)
        prev = lead
    switches = sum(1 for a, b in zip(leads, leads[1:])
                   if a is not None and b is not None and a != b)
    return round(switches / max(1, bars - 1), 2)


def subject_bearer(placed: list[Placed], n_voices: int, bar: Fraction) -> tuple[list, list]:
    """Per bar, the voice bearing a full subject statement (role 'S'), and the tenure spans of
    that bearer -- the dynamic-prominence rotation (sec 1.3)."""
    bars: int = _bar_count(placed, bar)
    timeline: list[int | None] = []
    for b in range(bars):
        lo, hi = b * bar, (b + 1) * bar
        counts = {v: sum(1 for p in placed if p.voice == v and p.role == "S" and lo <= p.onset < hi)
                  for v in range(n_voices)}
        best: int = max(counts.values())
        timeline.append(None if best == 0 else [v for v, c in counts.items() if c == best][0])
    spans: list[tuple[int, int]] = []
    cur: int | None = None
    run: int = 0
    for x in timeline + [None]:
        if x == cur and x is not None:
            run += 1
        else:
            if cur is not None and run > 0:
                spans.append((cur, run))
            cur, run = x, 1 if x is not None else 0
    return timeline, spans


def hold_share(placed: list[Placed], n_voices: int, beat: Fraction) -> dict[int, float]:
    """Of the beats where all voices sound, the share on which each voice holds the longest note
    -- support rotation (mined target: the inner voice holds most)."""
    end: Fraction = max(p.off for p in placed)
    hold = {v: 0 for v in range(n_voices)}
    full: int = 0
    t: Fraction = Fraction(0)
    while t < end:
        snd = [_sounding(placed, v, t) for v in range(n_voices)]
        if all(s is not None for s in snd):
            full += 1
            longest: int = max(range(n_voices), key=lambda v: (snd[v].duration, v))
            hold[longest] += 1
        t += beat
    return {v: round(100 * hold[v] / full, 1) for v in range(n_voices)} if full else {}
