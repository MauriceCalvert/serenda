# lawcheck: M008 analysis tool -- the S0 texture grammar's LINE and HARMONY tables (contour arcs, Q0 quotes, melodic profile, approach bound, quality-tone carriers, strong-beat members): one function per table
"""texture_grammar_line -- WHERE a non-runner goes: its contour over a turn, its intervals, whether it quotes
the runner, who sounds a chord's quality tone, and which member it sounds on a strong beat.

Design: `docs/Tier3_Design/prelude_voices.md` revision 4, sec 3.2 (Melody, Contour, Quotes, Harmony), sec 3.5
(Arcs, Quotes), sec 4.4 (contour, reversal veto), sec 4.8 (quality ownership: who carries the 7th), #0404
(a seventh row's rate depends on its span, so every carrier table is STRATIFIED BY CHORD SPAN) and sec 10
S0. Ratifies wf3 `m5_arcs.py` / `m5b_quotes_all.py` and wf1 `texture.py` (F) on the shared geometry.

Definitions written before their results were read (wf3):
  * ARC over a turn (maximal run of one lone runner, >= 2 bars): the companion's duration-weighted bar
    medians, tacet bars skipped, >= 2 kept; level (range <= 2), rise (every step >= -1, net >= +2), fall
    (every step <= +1, net <= -2), arch / trough (>= 3 medians, an interior median 2 beyond both ends one
    way and not the other), else other; REVERSAL = a step of more than 1 semitone against the net sign
    (turns with |net| >= 2). The length class counts the medians kept: 2, 3-4, 5+. The shape table by length
    and class is staged twice: as measured, and over the PLAN VOCABULARY a CompanionArc can hold (rise, fall,
    arch, level; sec 4.3), trough and other excluded and counted (`texture_grammar_stats`; re-staged 2026-09-25).
  * Q0 QUOTE (corpus3): a companion bar (onset role C, >= 5 onsets) shares a 4-interval gram (interval sign x
    size class {repeat, <= 2, <= 4, > 4} with its inter-onset intervals) with another voice's onset-role R
    bar in bars b-2..b (near); baselines: the far set (>= 8 bars away) sliced to the near count (corpus3's),
    and an equal-bar far window (b+8..b+10, else b-10..b-8). A GENERIC gram is four same-direction steps
    (size class 1), as the wf3 code reads it (an all-repeat gram is not generic there).
CAVEAT #0471: the source MIDI stores a unison once, so quote and member counts inherit a missing shared pitch.
"""
from __future__ import annotations

import collections
import math
from typing import Mapping, Sequence

import nvoice_corpus as nc
import texture_grammar_stats as st
from common.constants_harmonic_grammar import MIN_SEVENTH_SPAN
from texture_grammar_artic import ATTACK_TOLERANCE, POS_WINDOW, bar_positions
from texture_grammar_clock import RANK_NAMES, runner_states, turns_of
from nvoice_rank import CLASS_PRINCIPAL, CLASS_RUNNER, CLASS_SECONDARY   # the companion class has ONE home
from texture_grammar_roles import Studied, klass_of
from theory.chord_spelling import quality_pcs, quality_tone_pcs
from theory.metre import is_compound_metre

LEVEL_RANGE = 2
STEP_SLACK = 1
NET_MIN = 2
ARCH_MARGIN = 2
ARCH_MIN_MEDIANS = 3
LENGTH_SHORT, LENGTH_MID, LENGTH_LONG = "2", "3-4", "5+"
SHAPE_LEVEL, SHAPE_RISE, SHAPE_FALL, SHAPE_ARCH, SHAPE_TROUGH, SHAPE_OTHER = (
    "level", "rise", "fall", "arch", "trough", "other")
ARC_PLAN_SHAPES = (SHAPE_RISE, SHAPE_FALL, SHAPE_ARCH, SHAPE_LEVEL)   # sec 4.3 CompanionArc.shape
ARC_EXCLUDED_SHAPES = (SHAPE_TROUGH, SHAPE_OTHER)                    # no CompanionArc holds them
ARC_VARIABLES = ("turn_length", "class")
MID_MAX_MEDIANS = 4
GRAM_INTERVALS = 4
QUOTE_MIN_ONSETS = 5
NEAR_LAG_BARS = 2
FAR_MIN_DISTANCE = 8
FAR_WINDOW_FIRST, FAR_WINDOW_LAST = 8, 10
STEP_MAX, THIRD_MAX, FIFTH_MAX = 2, 4, 7
IOI_PLACES = 5          # an inter-onset interval inside a gram, in whole notes
APPROACH_QUANTILES = (0.5, 0.9, 0.99)
ANY = "ANY"
NOBODY = "nobody"
TONE_SEVENTH = "seventh"
TONE_ALTERED_FIFTH = "altered_fifth"
Gram = tuple[tuple[int, float], ...]        # GRAM_INTERVALS x (interval size class, inter-onset interval)
NEGATIVE_QUOTE = "a companion bar does not quote the runner: the near share is no greater than the far window's"
QUOTE_METHOD = ("Q0 (module docstring): a 4-interval gram shared with another voice's onset-role-R bar in "
                "bars b-2..b, against the equal-bar far window b+8..b+10 (else b-10..b-8); the registered "
                "comparison is near <= far window, and the one-sided Fisher p is reported beside it")
NEGATIVE_SOURCE = "prelude_voices.md sec 4.3 (negative results), sec 3.2, sec 3.5, sec 10 S0 (the prediction)"


# --- contour --------------------------------------------------------------------------------------------------

def arc_shape(medians: Sequence[float]) -> tuple[str, float, bool]:
    """(shape, net, reversal) of a turn's bar medians (module docstring)."""
    assert len(medians) >= 2, "arc_shape: a contour needs at least two bar medians"
    net = medians[-1] - medians[0]
    steps = [b - a for a, b in zip(medians, medians[1:])]
    if max(medians) - min(medians) <= LEVEL_RANGE:
        return SHAPE_LEVEL, net, False
    reversal = abs(net) >= NET_MIN and any((x < -STEP_SLACK if net > 0 else x > STEP_SLACK) for x in steps)
    if all(x >= -STEP_SLACK for x in steps) and net >= NET_MIN:
        return SHAPE_RISE, net, reversal
    if all(x <= STEP_SLACK for x in steps) and net <= -NET_MIN:
        return SHAPE_FALL, net, reversal
    if len(medians) >= ARCH_MIN_MEDIANS:
        inner = medians[1:-1]
        up = max(inner) >= max(medians[0], medians[-1]) + ARCH_MARGIN
        down = min(inner) <= min(medians[0], medians[-1]) - ARCH_MARGIN
        if up != down:
            return (SHAPE_ARCH if up else SHAPE_TROUGH), net, reversal
    return SHAPE_OTHER, net, reversal


def length_class(medians: int) -> str:
    return LENGTH_SHORT if medians == 2 else LENGTH_MID if medians <= MID_MAX_MEDIANS else LENGTH_LONG


def arcs(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    names = RANK_NAMES[voices]
    shapes: dict[tuple[str, ...], collections.Counter] = collections.defaultdict(collections.Counter)
    nets: dict[tuple[str, ...], list[float]] = collections.defaultdict(list)
    reversals: dict[tuple[str, ...], list[int]] = collections.defaultdict(lambda: [0, 0])
    for s in studied:
        p = s.piece
        for turn in turns_of(runner_states(p)):
            if turn.length < 2:
                continue
            for c in range(voices):
                if c == turn.owner:
                    continue
                cells = [p.bars[b][c] for b in range(turn.start, turn.start + turn.length)]
                medians = [x.median for x in cells if x.role != nc.ROLE_TACET and x.median is not None]
                if len(medians) < 2:
                    continue
                shape, net, reversal = arc_shape(medians)
                lc = length_class(len(medians))
                klass = klass_of(c, turn.owner, voices)
                for key in ((names[turn.owner], names[c], lc), (names[turn.owner], names[c], "all"), (ANY, ANY, lc),
                            (ANY, ANY, "all"), (klass, lc), (klass, "all")):
                    shapes[key][shape] += 1
                    nets[key].append(net)
                    if abs(net) >= NET_MIN:
                        reversals[key][0] += reversal
                        reversals[key][1] += 1
    table = {}
    for key, counter in sorted(shapes.items()):
        n = sum(counter.values())
        table[st.key_text(key)] = {
            "turns": n, "shares": {k: st.share(v, n) for k, v in counter.most_common()},
            "monotone": st.share(counter[SHAPE_RISE] + counter[SHAPE_FALL], n), "net_q10_50_90": st.quantiles(nets[key]),
            "abs_net_q10_50_90": st.quantiles([abs(x) for x in nets[key]]),
            "reversal_against_net": {"reversals": reversals[key][0], "turns_with_net": reversals[key][1],
                                     "share": st.share(*reversals[key])}}
    by_length = {(key[1], key[0]): dict(v) for key, v in shapes.items()
                 if len(key) == 2 and key[1] != "all" and key[0] in (CLASS_PRINCIPAL, CLASS_SECONDARY)}
    return {"table": table,
            "backoff_shape_by_length_and_class": st.backoff_table(by_length, ARC_VARIABLES),
            "plan_vocabulary": st.vocabulary_table(by_length, ARC_VARIABLES, vocabulary=ARC_PLAN_SHAPES,
                                                   excluded=ARC_EXCLUDED_SHAPES)}


# --- quotes (Q0) -------------------------------------------------------------------------------------------------

def size_class(semitones: int) -> int:
    if semitones == 0:
        return 0
    size = 1 if abs(semitones) <= STEP_MAX else 2 if abs(semitones) <= THIRD_MAX else 3
    return int(math.copysign(size, semitones))


def grams(pitches: Sequence[int], onsets: Sequence[float]) -> set[Gram]:
    """Every 4-interval window of (size class, inter-onset interval)."""
    assert len(pitches) == len(onsets), "grams: one pitch per onset"
    out: set[Gram] = set()
    for i in range(len(pitches) - GRAM_INTERVALS):
        out.add(tuple((size_class(pitches[j + 1] - pitches[j]), round(onsets[j + 1] - onsets[j], IOI_PLACES))
                      for j in range(i, i + GRAM_INTERVALS)))
    return out


def generic(gram: Gram) -> bool:
    """Four steps in one direction (the wf3 code's reading)."""
    return all(abs(size) == 1 for size, _ in gram) and len({size > 0 for size, _ in gram}) == 1


def _runner_grams(piece: nc.NVoicePiece, bars: Sequence[int], exclude: int) -> set[Gram]:
    found: set[Gram] = set()
    for bb in bars:
        if not 0 <= bb < piece.n_bars:
            continue
        for v, cell in enumerate(piece.bars[bb]):
            if v != exclude and cell.onset_role == nc.ROLE_RUNNER:
                found |= grams(cell.pitches, cell.onsets)
    return found


def quotes_q0(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    names = RANK_NAMES[voices]
    res: dict[str, list[int]] = collections.defaultdict(lambda: [0] * 8)
    for s in studied:
        p = s.piece
        for b in range(p.n_bars):
            for v in range(voices):
                cell = p.bars[b][v]
                if cell.onset_role != nc.ROLE_COMPANION or len(cell.pitches) < QUOTE_MIN_ONSETS:
                    continue
                own = grams(cell.pitches, cell.onsets)
                near = _runner_grams(p, range(b - NEAR_LAG_BARS, b + 1), v)
                if not near:
                    continue
                far = _runner_grams(p, [bb for bb in range(p.n_bars) if abs(bb - b) >= FAR_MIN_DISTANCE], v)
                window = ([bb for bb in range(b + FAR_WINDOW_FIRST, b + FAR_WINDOW_LAST + 1) if bb < p.n_bars]
                          or list(range(b - FAR_WINDOW_LAST, b - FAR_WINDOW_FIRST + 1)))
                far_window = _runner_grams(p, window, v)
                x = res[names[v]]
                hit = own & near
                x[0] += bool(hit)
                x[1] += 1
                x[2] += any(not generic(g) for g in hit)
                if far:
                    x[3] += bool(own & set(sorted(far)[:len(near)]))
                    x[4] += 1
                if far_window:
                    x[5] += bool(own & far_window)
                    x[6] += 1
                    x[7] += any(not generic(g) for g in own & far_window)
    ranks = {k: _quote_rank(x) for k, x in sorted(res.items())}
    return {"caveat": nc.CAVEAT_0471, "note": "descriptive: the quote class is decided by the pre-registered Q3 test "
                                             "on 4-voice FIG_SOLO inner voices (data/mined/nvoice/quotes_4v), not here",
            "by_companion_rank": ranks,
            "negative_results": [_quote_negative(rank, cell) for rank, cell in ranks.items()]}


def _quote_rank(x: Sequence[int]) -> dict[str, object]:
    """One companion rank's Q0 counts: near, its non-generic part, the two far baselines and the two tests."""
    return {
        "near": {"hits": x[0], "n": x[1], "share": st.share(x[0], x[1])},
        "near_non_generic": {"hits": x[2], "n": x[1], "share": st.share(x[2], x[1])},
        "corpus3_sliced_far": {"hits": x[3], "n": x[4], "share": st.share(x[3], x[4])},
        "far_window": {"hits": x[5], "n": x[6], "share": st.share(x[5], x[6])},
        "far_window_non_generic": {"hits": x[7], "n": x[6], "share": st.share(x[7], x[6])},
        "fisher_near_greater_than_far_window_p": round(st.fisher_greater(x[0], x[1], x[5], x[6]), st.P_PLACES),
        "fisher_non_generic_near_greater_p": round(st.fisher_greater(x[2], x[1], x[7], x[6]), st.P_PLACES),
        "near_at_most_far_window": (x[0] / x[1] <= x[5] / x[6]) if x[1] and x[6] else None}


def _quote_negative(rank: str, cell: Mapping[str, object]) -> dict[str, object]:
    """sec 4.3's "no quoting" negative for one companion rank, written as a record: the REGISTERED comparison
    (near <= far window) decides the verdict, and a rank with no far window decides nothing at all."""
    holds = cell["near_at_most_far_window"]
    assert holds is None or isinstance(holds, bool), f"_quote_negative: {rank} registered comparison is {holds!r}"
    return st.negative_result(
        f"{NEGATIVE_QUOTE} (companion rank {rank})", method=QUOTE_METHOD,
        evidence={"near": cell["near"], "far_window": cell["far_window"],
                  "fisher_near_greater_than_far_window_p": cell["fisher_near_greater_than_far_window_p"],
                  "registered_comparison_near_at_most_far_window": holds},
        holds=holds, source=NEGATIVE_SOURCE)


# --- melody and approach -------------------------------------------------------------------------------------------

def interval_class(semitones: int) -> str:
    size = abs(semitones)
    return ("repeat" if size == 0 else "step" if size <= STEP_MAX else "third" if size <= THIRD_MAX
            else "fourth_fifth" if size <= FIFTH_MAX else "large")


def _top_pitches(stream: nc.Stream) -> dict[float, int]:
    top: dict[float, int] = {}
    for n in stream.notes:
        top[n.off] = max(top.get(n.off, -1), n.pitch)
    return top


def melodic_profile(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """wf1 texture.py (F): successive onsets of one voice inside all-sounding bars at an unchanged BAR rank."""
    names = RANK_NAMES[voices]
    counts: dict[tuple[str, str], collections.Counter] = collections.defaultdict(collections.Counter)
    for s in studied:
        p = s.piece
        for v in range(voices):
            top = _top_pitches(p.voices[v])
            onsets = p.voices[v].onsets
            for a, z in zip(onsets, onsets[1:]):
                b, b2 = int(math.floor(a / p.bar_len + nc.EPS)), int(math.floor(z / p.bar_len + nc.EPS))
                if b >= p.n_bars or b2 >= p.n_bars or p.bar_ranks[b2][v] != p.bar_ranks[b][v]:
                    continue
                if any(cell.role == nc.ROLE_TACET for cell in p.bars[b]):
                    continue
                counts[(names[p.bar_ranks[b][v]], p.bars[b][v].role)][interval_class(top[z] - top[a])] += 1
    return st.backoff_table({k: dict(v) for k, v in counts.items()}, ("bar_rank", "role"))


def _beat(piece: nc.NVoicePiece) -> float:
    units = nc.COMPOUND_BEAT_UNITS if is_compound_metre((piece.time_num, piece.time_den)) else 1
    return units / piece.time_den


def approach(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """sec 4.5 approach row: |interval| into every non-runner onset of a lone-runner bar from the voice's previous
    onset; into a held bar; and a re-entry after at least a beat of silence."""
    names = RANK_NAMES[voices]
    groups: dict[tuple[str, str], list[tuple[int, str]]] = collections.defaultdict(list)
    for s in studied:
        p = s.piece
        for c in range(voices):
            top = _top_pitches(p.voices[c])
            ends: dict[float, float] = collections.defaultdict(float)
            for n in p.voices[c].notes:
                ends[n.off] = max(ends[n.off], n.end)
            onsets = p.voices[c].onsets
            for prev, cur in zip(onsets, onsets[1:]):
                b = int(math.floor(cur / p.bar_len + nc.EPS))
                runner = p.lone_runner(b) if b < p.n_bars else None
                if runner is None or runner == c:
                    continue
                klass = klass_of(c, runner, voices)
                where = f"{p.key.label} bar {b + 1} {names[c]}"
                size = abs(top[cur] - top[prev])
                groups[(klass, "all")].append((size, where))
                if p.bars[b][c].role == nc.ROLE_HELD:
                    groups[(klass, "into_held_bar")].append((size, where))
                if cur - ends[prev] >= _beat(p) - nc.EPS:
                    groups[(klass, "re_entry_after_a_beat")].append((size, where))
    return {st.key_text(k): {"n": len(v), "q50_90_99": st.quantiles([x for x, _ in v], APPROACH_QUANTILES),
                             "max": max(x for x, _ in v), "within_octave": st.share(sum(1 for x, _ in v if x <= nc.OCTAVE), len(v)),
                             "beyond_octave": [f"{w}: {x}" for x, w in v if x > nc.OCTAVE]}
            for k, v in sorted(groups.items())}


# --- harmony: quality-tone carriers, strong-beat members ----------------------------------------------------------

def span_vs_bar(span: float, bar_len: float) -> str:
    if span < bar_len / 2 - nc.EPS:
        return "under_half_bar"
    return "half_bar_to_bar" if span < bar_len - nc.EPS else "bar_or_longer"


def span_vs_gate(span: float) -> str:
    return "at_most_min_seventh_span" if span <= float(MIN_SEVENTH_SPAN) + nc.EPS else "longer_than_min_seventh_span"


def _tones(window: nc.ChordWindow) -> dict[str, frozenset[int]]:
    """HEAD's quality tones (theory.chord_spelling), split into the seventh (members beyond the triad) and an altered fifth."""
    tones = quality_tone_pcs(chord_pcs=quality_pcs(root_pc=window.root_pc, quality=window.quality), root_pc=window.root_pc)
    seventh = tones & (window.members - window.triad)
    return {TONE_SEVENTH: seventh, TONE_ALTERED_FIFTH: tones - seventh}


def _carriers(piece: nc.NVoicePiece, window: nc.ChordWindow, tones: frozenset[int]) -> list[int]:
    return [r for r in range(len(piece.voices))
            if any(n.pitch % nc.PITCH_CLASSES in tones for n in piece.voices[r].notes
                   if n.off < window.end - nc.EPS and n.end > window.onset + nc.EPS)]


def quality_carriers(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """sec 4.8 / #0404: who sounds a labelled quality tone inside its chord window, stratified by the window's span."""
    names = RANK_NAMES[voices]
    by_bar: dict[tuple[str, ...], collections.Counter] = collections.defaultdict(collections.Counter)
    by_gate: dict[tuple[str, ...], collections.Counter] = collections.defaultdict(collections.Counter)
    by_rank: dict[tuple[str, ...], collections.Counter] = collections.defaultdict(collections.Counter)
    rows: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for s in studied:
        p = s.piece
        for w in s.windows:
            b = int(math.floor(w.onset / p.bar_len + nc.EPS))
            if b >= p.n_bars:
                continue
            rows["all_windows"][span_vs_bar(w.end - w.onset, p.bar_len)] += 1
            runner = p.lone_runner(b)
            for kind, tones in _tones(w).items():
                if not tones:
                    continue
                rows[kind][span_vs_bar(w.end - w.onset, p.bar_len)] += 1
                carriers = _carriers(p, w, tones)
                by_rank[(kind, span_vs_bar(w.end - w.onset, p.bar_len))]["+".join(names[r] for r in carriers) or NOBODY] += 1
                if runner is None:
                    continue
                order = (CLASS_RUNNER, CLASS_PRINCIPAL, CLASS_SECONDARY)
                label = "+".join(sorted({klass_of(r, runner, voices) for r in carriers}, key=order.index)) or NOBODY
                by_bar[(kind, span_vs_bar(w.end - w.onset, p.bar_len), names[runner])][label] += 1
                by_gate[(kind, span_vs_gate(w.end - w.onset), names[runner])][label] += 1
    return {
        "caveat": nc.CAVEAT_0471,
        "labels": "tHarmony beat-window rows; a quality tone per theory.chord_spelling.quality_tone_pcs (HEAD)",
        "windows_by_span": {k: {"n": sum(v.values()), "shares": {c: st.share(x, sum(v.values())) for c, x in v.most_common()}}
                            for k, v in sorted(rows.items())},
        "lone_runner_bars_by_span_vs_bar": st.backoff_table({k: dict(v) for k, v in by_bar.items()},
                                                             ("tone", "span_vs_bar", "runner_seat")),
        "lone_runner_bars_by_span_vs_min_seventh_span": st.backoff_table(
            {k: dict(v) for k, v in by_gate.items()}, ("tone", "span_vs_min_seventh_span", "runner_seat")),
        "every_bar_by_rank": {st.key_text(k): {"n": sum(v.values()), "shares": {c: st.share(x, sum(v.values()))
                                                                               for c, x in v.most_common()}}
                              for k, v in sorted(by_rank.items())},
    }


def member_role(pc: int, window: nc.ChordWindow) -> str:
    return nc.chord_degree(window, pc)


def strong_beat_members(studied: Sequence[Studied], voices: int) -> dict[str, object]:
    """sec 10 S0 (N=2): the non-runner's chord member on every strong beat of a lone-runner bar, sounding and attacked."""
    names = RANK_NAMES[voices]
    sounding: dict[tuple[str, ...], collections.Counter] = collections.defaultdict(collections.Counter)
    attacked: dict[tuple[str, ...], collections.Counter] = collections.defaultdict(collections.Counter)
    for s in studied:
        p = s.piece
        strong = [(off, pos) for off, pos in bar_positions(p.time_num, p.time_den) if pos != POS_WINDOW]
        for b in range(p.n_bars):
            runner = p.lone_runner(b)
            if runner is None:
                continue
            for off, pos in strong:
                t = b * p.bar_len + off
                w = nc.chord_at(s.windows, t)
                if w is None:
                    continue
                for c in (r for r in range(voices) if r != runner):
                    note = p.sounding_at(c, t)
                    label = "silent" if note is None else member_role(note.pitch % nc.PITCH_CLASSES, w)
                    sounding[(names[runner], names[c], pos)][label] += 1
                    if p.attack_at(c, t, ATTACK_TOLERANCE):
                        attacked[(names[runner], names[c], pos)][label] += 1
    return {"caveat": nc.CAVEAT_0471,
            "sounding": st.backoff_table({k: dict(v) for k, v in sounding.items()},
                                          ("runner_seat", "companion_rank", "position")),
            "attacked_tolerance_1_48": st.backoff_table({k: dict(v) for k, v in attacked.items()},
                                                         ("runner_seat", "companion_rank", "position"))}

