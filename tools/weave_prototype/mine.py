"""Weave-grammar and perceptual-correlate measurements of a surface."""
from __future__ import annotations

from fractions import Fraction
from typing import Dict, List, Optional, Sequence, Tuple

from pitch_model import Metre, Note


def _grid_slots(notes: Sequence[Note], metre: Metre) -> List[Fraction]:
    end = max(n.off for n in notes)
    slots = []
    t = Fraction(0)
    while t < end:
        slots.append(t)
        t += metre.grid
    return slots


def _sounding(notes: Sequence[Note], v: int, t: Fraction) -> Optional[Note]:
    for n in notes:
        if n.voice == v and n.on <= t < n.off:
            return n
    return None


def measure(notes: Sequence[Note], metre: Metre, n_voices: int,
            beat: Fraction = Fraction(1, 4)) -> Dict[str, object]:
    notes = sorted(notes, key=lambda n: (n.on, n.voice))
    end = max(n.off for n in notes)
    n_bars = int(end / metre.bar) + (0 if end % metre.bar == 0 else 1)
    slots = _grid_slots(notes, metre)
    out: Dict[str, object] = {"bars": n_bars}

    # rest % per voice (whole piece, and from that voice's first entry)
    rest, rest_post = {}, {}
    first_on = {v: min((n.on for n in notes if n.voice == v)) for v in range(n_voices)}
    for v in range(n_voices):
        sounding_time = sum((n.dur for n in notes if n.voice == v), Fraction(0))
        rest[v] = float(1 - sounding_time / end)
        span = end - first_on[v]
        rest_post[v] = float(1 - sounding_time / span)
    out["rest_pct"] = {v: round(rest[v] * 100, 1) for v in rest}
    out["rest_pct_post_entry"] = {v: round(rest_post[v] * 100, 1) for v in rest_post}
    out["rest_pct_pooled"] = round(sum(rest.values()) / n_voices * 100, 1)

    # cells (continuous sounding runs) and rests per voice, in beats
    cells: Dict[int, List[float]] = {v: [] for v in range(n_voices)}
    rests: List[float] = []
    for v in range(n_voices):
        ns = [n for n in notes if n.voice == v]
        run_start = ns[0].on
        prev_off = ns[0].off
        for n in ns[1:]:
            if n.on > prev_off:
                cells[v].append(float((prev_off - run_start) / beat))
                rests.append(float((n.on - prev_off) / beat))
                run_start = n.on
            prev_off = n.off
        cells[v].append(float((prev_off - run_start) / beat))
    pooled = sorted(x for v in cells for x in cells[v])
    out["cell_beats_median_per_voice"] = {v: round(_med(cells[v]), 2) for v in cells}
    out["cell_beats_median_pooled"] = round(_med(pooled), 2)
    out["rest_beats_median"] = round(_med(sorted(rests)), 2) if rests else None
    out["n_rests"] = len(rests)

    # dovetail at the finest grid: among slots where all voices sound,
    # fraction where all attack; plus fraction where >=2 attack
    all_sound = 0
    all_attack = 0
    two_attack = 0
    for t in slots:
        snd = [_sounding(notes, v, t) for v in range(n_voices)]
        if any(s is None for s in snd):
            continue
        all_sound += 1
        atk = sum(1 for s in snd if s is not None and s.on == t)
        if atk == n_voices:
            all_attack += 1
        if atk >= 2:
            two_attack += 1
    out["all_sound_slots"] = all_sound
    out["all_attack_pct_of_all_sound"] = round(100 * all_attack / all_sound, 1) if all_sound else None
    out["ge2_attack_pct_of_all_sound"] = round(100 * two_attack / all_sound, 1) if all_sound else None

    # momentary lead (busiest voice per bar, hysteresis on ties) and switch rate
    leads: List[Optional[int]] = []
    prev_lead: Optional[int] = None
    for b in range(n_bars):
        t0, t1 = b * metre.bar, (b + 1) * metre.bar
        counts = {v: sum(1 for n in notes if n.voice == v and t0 <= n.on < t1)
                  for v in range(n_voices)}
        best = max(counts.values())
        cand = [v for v, c in counts.items() if c == best]
        lead = prev_lead if prev_lead in cand else cand[0]
        leads.append(lead if best > 0 else None)
        prev_lead = lead
    switches = sum(1 for a, b2 in zip(leads, leads[1:]) if a is not None and b2 is not None and a != b2)
    out["busiest_switch_per_bar"] = round(switches / max(1, n_bars - 1), 2)
    out["busiest_timeline"] = leads

    # structural lead: subject-bearer per bar from provenance (line name 'S')
    bearer: List[Optional[int]] = []
    for b in range(n_bars):
        t0, t1 = b * metre.bar, (b + 1) * metre.bar
        counts = {v: 0 for v in range(n_voices)}
        for n in notes:
            if t0 <= n.on < t1 and ":S" in n.prov and ":S[" not in n.prov:
                counts[n.voice] += 1
        best = max(counts.values())
        bearer.append(None if best == 0 else [v for v, c in counts.items() if c == best][0])
    out["subject_bearer_timeline"] = bearer
    spans: List[Tuple[int, int]] = []
    cur, ln = None, 0
    for x in bearer + [None]:
        if x == cur and x is not None:
            ln += 1
        else:
            if cur is not None and ln > 0:
                spans.append((cur, ln))
            cur, ln = x, 1 if x is not None else 0
    out["subject_tenure_spans"] = spans

    # support share: per beat, the voice sounding its longest note (or resting)
    support_time = {v: 0 for v in range(n_voices)}
    hold_time = {v: 0 for v in range(n_voices)}
    n_beats = 0
    n_full = 0
    t = Fraction(0)
    while t < end:
        snd = [_sounding(notes, v, t) for v in range(n_voices)]
        durs = {v: (float(snd[v].dur) if snd[v] else 99.0) for v in range(n_voices)}
        sup = max(durs, key=lambda v: (durs[v], v))
        support_time[sup] += 1
        n_beats += 1
        if all(s is not None for s in snd):
            n_full += 1
            hv = max(range(n_voices), key=lambda v: (durs[v], v))
            hold_time[hv] += 1
        t += beat
    out["support_share_pct"] = {v: round(100 * support_time[v] / n_beats, 1)
                                for v in range(n_voices)}
    out["hold_share_while_all_sound_pct"] = {
        v: round(100 * hold_time[v] / n_full, 1) for v in range(n_voices)} if n_full else None

    # register: per-voice median midi, pair gaps, crossings
    med_midi = {}
    for v in range(n_voices):
        ms = sorted(n.sp.midi for n in notes if n.voice == v)
        med_midi[v] = ms[len(ms) // 2]
    out["median_midi"] = med_midi
    top_gaps, bot_gaps, crossings, pair_slots = [], [], 0, 0
    for t in slots:
        snd = [(v, _sounding(notes, v, t)) for v in range(n_voices)]
        act = [(v, s) for v, s in snd if s is not None]
        if len(act) < 2:
            continue
        pair_slots += 1
        order = sorted(act, key=lambda vs: -vs[1].sp.midi)
        if [v for v, _ in order] != sorted([v for v, _ in act]):
            crossings += 1
        if len(order) >= 2:
            top_gaps.append(order[0][1].sp.midi - order[1][1].sp.midi)
        if len(order) >= 3:
            bot_gaps.append(order[-2][1].sp.midi - order[-1][1].sp.midi)
    out["top_pair_gap_median"] = _med(sorted(top_gaps)) if top_gaps else None
    out["bottom_pair_gap_median"] = _med(sorted(bot_gaps)) if bot_gaps else None
    out["crossing_pct_of_pair_slots"] = round(100 * crossings / pair_slots, 1) if pair_slots else 0

    # per-voice apex (midi, bar) and per-bar median envelope
    apex = {}
    env: Dict[int, List[Optional[int]]] = {}
    for v in range(n_voices):
        ns = [n for n in notes if n.voice == v]
        top = max(ns, key=lambda n: n.sp.midi)
        apex[v] = (top.sp.midi, metre.bar_index(top.on) + 1)
        env[v] = []
        for b in range(n_bars):
            t0, t1 = b * metre.bar, (b + 1) * metre.bar
            ms = sorted(n.sp.midi for n in ns if n.on < t1 and n.off > t0)
            env[v].append(ms[len(ms) // 2] if ms else None)
    out["apex_midi_bar"] = apex
    out["envelope_median_midi_per_bar"] = env
    return out


def _med(xs: List[float]) -> float:
    assert xs
    s = sorted(xs)
    n = len(s)
    return float(s[n // 2]) if n % 2 == 1 else (s[n // 2 - 1] + s[n // 2]) / 2.0
