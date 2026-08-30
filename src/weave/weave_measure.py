# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Weave-grammar and perceptual measurement of a woven surface (design nvoice_weave_realizer, Step 5).

The correlates the woven output is compared against the mined bands: rest %, register-graded cell
lengths, the 16th-grid DOVETAIL (the block-vs-weave distinction), register pair gaps and
crossings, per-line apexes, plus the role correlates (weave_measure_roles). Diagnostic only -- the
counterpoint gate is the floor and the ear is the goal; these numbers say whether the texture
carries the grammar, they never gate.
"""
from fractions import Fraction

from weave.weave_measure_roles import busiest_switch_per_bar, hold_share, subject_bearer
from weave.weave_note import Placed

_SIXTEENTH: Fraction = Fraction(1, 16)
_BEAT: Fraction = Fraction(1, 4)


def _median(xs: list[float]) -> float:
    s: list[float] = sorted(xs)
    n: int = len(s)
    assert n > 0, "median of empty"
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2  # lawcheck: L028 mean of two same-unit list values


def _cells_beats(placed: list[Placed], voice: int) -> list[float]:
    ns: list[Placed] = sorted((p for p in placed if p.voice == voice), key=lambda p: p.onset)
    if not ns:
        return []
    cells: list[float] = []
    start, prev_off = ns[0].onset, ns[0].off
    for p in ns[1:]:
        if p.onset > prev_off:
            cells.append(float((prev_off - start) / _BEAT))
            start = p.onset
        prev_off = max(prev_off, p.off)
    cells.append(float((prev_off - start) / _BEAT))
    return cells


def _rest_pct(placed: list[Placed], voice: int, end: Fraction) -> float:
    sounding: Fraction = sum((p.duration for p in placed if p.voice == voice), Fraction(0))
    first: Fraction = min(p.onset for p in placed if p.voice == voice)
    span: Fraction = end - first
    return round(float(1 - sounding / span) * 100, 1) if span > 0 else 0.0


def _dovetail(placed: list[Placed], n_voices: int, end: Fraction) -> float:
    all_sound: int = 0
    all_attack: int = 0
    t: Fraction = Fraction(0)
    while t < end:
        snd = [next((p for p in placed if p.voice == v and p.onset <= t < p.off), None)
               for v in range(n_voices)]
        if all(s is not None for s in snd):
            all_sound += 1
            if all(s.onset == t for s in snd):
                all_attack += 1
        t += _SIXTEENTH
    return round(100 * all_attack / all_sound, 1) if all_sound else 0.0


def _register(placed: list[Placed], n_voices: int, end: Fraction) -> dict:
    med = {}
    for v in range(n_voices):
        ms = sorted(p.pitch for p in placed if p.voice == v)
        med[v] = ms[len(ms) // 2] if ms else None
    top_gaps: list[int] = []
    bot_gaps: list[int] = []
    crossings: int = 0
    slots: int = 0
    t: Fraction = Fraction(0)
    while t < end:
        act = sorted(
            ((v, p) for v in range(n_voices)
             for p in [next((q for q in placed if q.voice == v and q.onset <= t < q.off), None)]
             if p is not None), key=lambda vp: -vp[1].pitch)
        if len(act) >= 2:
            slots += 1
            if [v for v, _ in act] != sorted(v for v, _ in act):
                crossings += 1
            top_gaps.append(act[0][1].pitch - act[1][1].pitch)
        if len(act) >= 3:
            bot_gaps.append(act[-2][1].pitch - act[-1][1].pitch)
        t += _SIXTEENTH
    return {
        "median_midi": med,
        "top_pair_gap_median": _median([float(x) for x in top_gaps]) if top_gaps else None,
        "bottom_pair_gap_median": _median([float(x) for x in bot_gaps]) if bot_gaps else None,
        "crossing_pct": round(100 * crossings / slots, 1) if slots else 0.0,
    }


def measure(placed: list[Placed], metre: tuple[int, int], n_voices: int) -> dict:
    """The weave-grammar and role correlates of ``placed`` (a gated surface)."""
    bar: Fraction = Fraction(metre[0], metre[1])
    end: Fraction = max(p.off for p in placed)
    timeline, spans = subject_bearer(placed, n_voices, bar)
    apex = {v: max((p.pitch for p in placed if p.voice == v), default=None) for v in range(n_voices)}
    out: dict = {
        "bars": int(end / bar) + (0 if end % bar == 0 else 1),
        "rest_pct": {v: _rest_pct(placed, v, end) for v in range(n_voices)},
        "cell_beats_median": {
            v: round(_median(_cells_beats(placed, v)), 2) if _cells_beats(placed, v) else None
            for v in range(n_voices)},
        "dovetail_all_attack_pct": _dovetail(placed, n_voices, end),
        "busiest_switch_per_bar": busiest_switch_per_bar(placed, n_voices, bar),
        "subject_bearer_timeline": timeline,
        "subject_tenure_spans": spans,
        "hold_share_pct": hold_share(placed, n_voices, _BEAT),
        "apex_midi": apex,
    }
    out.update(_register(placed, n_voices, end))
    return out
