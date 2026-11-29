# lawcheck: M008 analysis tool
"""mine_sinfonia_weave -- the chop-and-weave grammar of Bach's 15 keyboard Sinfonias.

The R5 dep-b realizer must turn a raw triple-invertible complex `{S, CS1, CS2}` (three
continuous co-equal lines -- a BLOCK) into Bach's WOVEN texture: each line CHOPPED into cells
and the cells REDISTRIBUTED across the three voices in time, so at any instant one voice
supports (holds or rests) while two weave, and the lead passes continuously. This tool mines,
from the corpus, the grammar that weave must reproduce -- so the weaver is grounded, not an
invented recipe (`workflow/way_of_working.md`).

Population: the 15 keyboard Sinfonias (three-part Inventions, BWV 787-801), 3-actuator (one
voice per actuator; voice separation stays refused). Sibling measurement:
`docs/Tier3_Design/nvoice_r3_5_inner_voice_measurement.md` (same population, tessitura/prominence).

REST DETECTION is the load-bearing read. `tNote.Duration` (via `load_movement` -> `Row.duration`)
is the NOTATED, rest-aware value: `canonical_quantise.quantise_duration` stores a value SHORTER
than the inter-onset interval when a rest follows. So within one voice a rest follows note i iff
`(offset[i+1] - offset[i]) - duration[i] > 0`, and that gap IS the rest -- no `release_tick` gate
read is needed (`quantise_duration.py`: the gate "serves only to detect that a REST follows").

Every function is pure over `corpus_reader.Row` lists (testable on synthetic voices, as
`feature_calc` is); the CLI is the driver. Reproduces r3_5's tessitura (73.3/65.7/53.3) and the
handoff's fragmentation numbers (14% 3-attack beats, top gap 7 / bottom 12) as validation, then
mines the new weave dimensions.

Usage (run from a checkout, or pass --db pointing at the main checkout's corpus/):
  .venv\\Scripts\\python.exe tools\\research\\mine_sinfonia_weave.py --db D:\\...\\corpus\\canonical.db
  .venv\\Scripts\\python.exe tools\\research\\mine_sinfonia_weave.py --db ... --write
"""
from __future__ import annotations

import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from statistics import mean, median

from analysis.io.corpus_provenance import require_current_interpret, stamp_of, to_json
from analysis.io.corpus_reader import Row, open_ro
from analysis.io.canonical_reader import load_movement
from analysis.io.mined_slice import slice_movements
from analysis.io.paths import mined_dir

_DEFAULT_DB = "corpus/canonical.db"
# The 15 keyboard Sinfonias, act=3, BWV 787-801 (BWV 80/156/826 excluded per r3_5): the `sinfonias`
# slice, read through `slice_movements` so a corpus rebuild that moves an id is REFUSED by the stamp
# check rather than silently mining other music. The literal id tuple that stood here went stale at a
# rebuild (1364/1366/... became other files, 1367 a four-actuator one) and the miner asserted.
SLICE: str = "sinfonias"
SINFONIA_COUNT: int = 15
ROLES = ("treble", "inner", "bass")     # tessitura identity, by mean MIDI
BEAT = 0.25                             # a quarter-note, in whole-note units (4/4 -> 4/bar)
SIXTEENTH = 0.0625                      # the finest structural currency
_EPS = 1e-6
_HEAD_MIN_INTERVALS = 4                 # feature_calc._lag's exact-match subject-head length
_HEAD_LOOK = 6                          # first N notes give the head (up to N-1 intervals)


# --- loading ------------------------------------------------------------------

@dataclass(frozen=True)
class Movement:
    movement_id: int
    voices: dict[str, list[Row]]        # role -> onset-sorted notes
    means: dict[str, float]             # role -> mean MIDI
    span: float                         # whole notes from movement start to last release
    bars: int
    duration_doubt: int


def sinfonia_ids(conn, db: str) -> tuple[int, ...]:
    """The 15 keyboard Sinfonias' movement ids, from the staged slice (stamp-checked)."""
    ids: tuple[int, ...] = tuple(sorted(slice_movements(conn=conn, db=db, slice_name=SLICE)))
    assert len(ids) == SINFONIA_COUNT, (
        f"the {SLICE!r} slice holds {len(ids)} movements, not the {SINFONIA_COUNT} Sinfonias "
        f"BWV 787-801; re-stage the slice")
    return ids


def load_sinfonia(conn, movement_id: int) -> Movement:
    """One sinfonia as three role-labelled voices (bass/inner/treble by mean MIDI)."""
    piece = load_movement(conn, movement_id)
    by_act: dict[str, list[Row]] = {}
    for r in piece.rows:
        by_act.setdefault(r.track, []).append(r)
    for rows in by_act.values():
        rows.sort(key=lambda r: (r.offset, -r.midi))
    assert len(by_act) == 3, (
        f"movement {movement_id}: expected 3 actuators (keyboard sinfonia), got {len(by_act)}. "
        f"r3_5 selects the 3-actuator sinfonias; this id is not one.")
    means = {a: mean(r.midi for r in rows) for a, rows in by_act.items()}
    low_to_high = sorted(by_act, key=lambda a: means[a])
    role_of = {low_to_high[0]: "bass", low_to_high[1]: "inner", low_to_high[2]: "treble"}
    voices = {role_of[a]: rows for a, rows in by_act.items()}
    span = max(r.offset + r.duration for r in piece.rows)
    bars = max(r.bar for r in piece.rows)
    doubt = int(piece.header.get("durationdoubt") or 0)
    return Movement(movement_id, voices, {role_of[a]: m for a, m in means.items()},
                    span, bars, doubt)


# --- A1: the chop (cells) -----------------------------------------------------

def cells(notes: list[Row]) -> list[list[Row]]:
    """Split a voice into contiguous sounding-runs -- a cell is the notes between rests."""
    assert notes, "cells() needs a non-empty voice"
    runs: list[list[Row]] = []
    cur = [notes[0]]
    for a, b in zip(notes, notes[1:]):
        if _rest_after(a, b) > _EPS:
            runs.append(cur)
            cur = [b]
        else:
            cur.append(b)
    runs.append(cur)
    return runs


def _rest_after(a: Row, b: Row) -> float:
    """Whole-note rest between consecutive same-voice notes (0 when a fills to b)."""
    return (b.offset - a.offset) - a.duration


def cell_span(cell: list[Row]) -> float:
    """A cell's sounding length in whole notes (first onset to last release)."""
    return (cell[-1].offset + cell[-1].duration) - cell[0].offset


# --- A2: rest grammar ---------------------------------------------------------

def rests(notes: list[Row]) -> list[tuple[float, float]]:
    """(rest_start_offset, rest_length) for every interior rest in a voice."""
    out: list[tuple[float, float]] = []
    for a, b in zip(notes, notes[1:]):
        gap = _rest_after(a, b)
        if gap > _EPS:
            out.append((a.offset + a.duration, gap))
    return out


_BEATS_PER_BAR = 4   # 4/4: the sinfonia population is all 4/4 (1 whole-note per bar)


def beat_position(offset: float) -> int:
    """Which quarter-beat of the bar a whole-note offset lands on (1..4 in 4/4)."""
    frac = offset - int(offset)                       # whole notes into the bar
    beat = int(round(frac / BEAT))                    # 0-based quarter-beat index
    return beat % _BEATS_PER_BAR + 1  # lawcheck: L028 quarter-beat index, 1-based, within a 4/4 bar


# --- A3: currency -------------------------------------------------------------

def currency(notes: list[Row]) -> Counter:
    """Note-value histogram (whole-note durations) -- the surface currency of a voice."""
    return Counter(round(r.duration, 4) for r in notes)


# --- the sounding model (shared by B4/B6/B7) ----------------------------------

def attacks_in(notes: list[Row], t0: float, t1: float) -> bool:
    """Does the voice attack (onset) anywhere in the slot [t0, t1)?"""
    return any(t0 - _EPS <= r.offset < t1 - _EPS for r in notes)


def pitch_at(notes: list[Row], t: float) -> int | None:
    """The MIDI of the note sounding at instant t, or None if the voice is silent there."""
    covering = [r for r in notes if r.offset - _EPS <= t < r.offset + r.duration - _EPS]
    return covering[-1].midi if covering else None


def sounding_at(notes: list[Row], t: float) -> bool:
    return pitch_at(notes, t) is not None


def _slots(span: float, step: float):
    i = 0
    while i * step < span - _EPS:
        yield i * step
        i += 1


# --- B4 / B6: occupancy per slot ----------------------------------------------

def attack_counts(voices: dict[str, list[Row]], span: float, step: float) -> Counter:
    """How many voices attack in each grid slot of width `step` -> Counter{0,1,2,3}."""
    out: Counter = Counter()
    for t in _slots(span, step):
        out[sum(1 for role in ROLES if attacks_in(voices[role], t, t + step))] += 1
    return out


def coincidence_all_sounding(voices: dict[str, list[Row]], span: float,
                             step: float = SIXTEENTH) -> Counter:
    """Among fine grid slots where ALL THREE voices sound, how many ATTACK in the slot.

    This is the weave's core, and the grid resolution matters: at the coarse quarter-beat a
    16th-running voice almost always has SOME onset, so a coarse count reads as a block. At
    the 16th (a 'quarter-beat' = a quarter of a beat), the three co-sounding voices rarely
    attack together -- one holds while the other two weave. Conditioned on all-3-sounding to
    separate the weave (who attacks) from presence (who is in)."""
    out: Counter = Counter()
    for t in _slots(span, step):
        if all(sounding_at(voices[role], t + step / 2) or attacks_in(voices[role], t, t + step)
               for role in ROLES):
            out[sum(1 for role in ROLES if attacks_in(voices[role], t, t + step))] += 1
    return out


def support_identity(voices: dict[str, list[Row]], span: float) -> Counter:
    """When exactly two voices attack a beat, which role is the (non-attacking) support."""
    out: Counter = Counter()
    for t in _slots(span, BEAT):
        active = [role for role in ROLES if attacks_in(voices[role], t, t + BEAT)]
        if len(active) == 2:
            (silent,) = [r for r in ROLES if r not in active]
            out[silent] += 1
    return out


def support_tenure(voices: dict[str, list[Row]], span: float) -> dict[str, list[int]]:
    """Per role: run-lengths (in beats) of consecutive beats the voice does NOT attack --
    how long it stays in a supporting posture (holding or resting) before re-entering."""
    out: dict[str, list[int]] = {r: [] for r in ROLES}
    for role in ROLES:
        run = 0
        for t in _slots(span, BEAT):
            if attacks_in(voices[role], t, t + BEAT):
                if run:
                    out[role].append(run)
                run = 0
            else:
                run += 1
        if run:
            out[role].append(run)
    return out


def sounding_counts_at_attacks(voices: dict[str, list[Row]]) -> Counter:
    """At every onset instant, how many voices are SOUNDING -> Counter{1,2,3}."""
    onsets = sorted({round(r.offset, 6) for role in ROLES for r in voices[role]})
    out: Counter = Counter()
    for t in onsets:
        out[sum(1 for role in ROLES if sounding_at(voices[role], t))] += 1
    return out


# --- B5: role rotation --------------------------------------------------------

def bar_leads(voices: dict[str, list[Row]], bars: int) -> list[str]:
    """Per bar, the role with the most onsets (the bar's 'lead'); '' if the bar is empty."""
    out: list[str] = []
    for b in range(1, bars + 1):
        cnt = {role: sum(1 for r in voices[role] if r.bar == b) for role in ROLES}
        if sum(cnt.values()) == 0:
            out.append("")
        else:
            out.append(max(ROLES, key=lambda r: cnt[r]))
    return out


def lead_switch_rate(leads: list[str]) -> float | None:
    """Fraction of adjacent (non-empty) bar pairs whose lead differs."""
    pairs = [(a, b) for a, b in zip(leads, leads[1:]) if a and b]
    if not pairs:
        return None
    return sum(1 for a, b in pairs if a != b) / len(pairs)


def onsets_per_bar(voices: dict[str, list[Row]], bars: int) -> dict[str, float]:
    return {role: len(voices[role]) / bars for role in ROLES}


def subject_entries(voices: dict[str, list[Row]]) -> list[tuple[float, str]]:
    """Every exact restatement of the subject head (first-entering voice's opening
    interval string, >= 4 intervals) in any voice -- (offset, role), onset-sorted.

    Exact CHROMATIC-interval match (feature_calc._lag's heuristic): a real/tonal answer
    transposed at the fifth changes some chromatic intervals and will NOT match, so this
    under-counts answers; the robust claim is the head's prime restatements, not every entry."""
    ordered = sorted(ROLES, key=lambda r: voices[r][0].offset)
    lead = voices[ordered[0]]
    head = [r.midi for r in lead[:_HEAD_LOOK]]
    head_iv = [b - a for a, b in zip(head, head[1:])]
    if len(head_iv) < _HEAD_MIN_INTERVALS:
        return []
    hits: list[tuple[float, str]] = []
    for role in ROLES:
        ms = [r.midi for r in voices[role]]
        iv = [b - a for a, b in zip(ms, ms[1:])]
        for start in range(0, len(iv) - len(head_iv) + 1):
            if iv[start:start + len(head_iv)] == head_iv:
                hits.append((voices[role][start].offset, role))
    hits.sort()
    return hits


# --- B7: dynamic register pairing ---------------------------------------------

@dataclass(frozen=True)
class Pairing:
    top_gaps: list[int]        # highest - middle sounding pitch, at each 3-sounding attack
    bottom_gaps: list[int]     # middle - lowest
    close_is_top: int          # samples where the top pair is the closer one
    crossings: int             # samples where pitch order != tessitura order
    total: int


def pairing_at_attacks(voices: dict[str, list[Row]]) -> Pairing:
    onsets = sorted({round(r.offset, 6) for role in ROLES for r in voices[role]})
    top: list[int] = []
    bot: list[int] = []
    close_top = cross = total = 0
    for t in onsets:
        ps = {role: pitch_at(voices[role], t) for role in ROLES}
        if any(p is None for p in ps.values()):
            continue
        by_pitch = sorted(ROLES, key=lambda r: ps[r])
        lo, mid, hi = (ps[by_pitch[0]], ps[by_pitch[1]], ps[by_pitch[2]])
        top.append(hi - mid)
        bot.append(mid - lo)
        total += 1
        if (hi - mid) < (mid - lo):
            close_top += 1
        if by_pitch != ["bass", "inner", "treble"]:
            cross += 1
    return Pairing(top, bot, close_top, cross, total)


# --- statistics helpers -------------------------------------------------------

def quant(xs: list[float]) -> dict[str, float]:
    """Distribution summary; empty -> all NaN so a caller sees the hole, not a 0."""
    if not xs:
        return {k: float("nan") for k in ("n", "median", "mean", "p10", "p25", "p75", "p90",
                                          "min", "max")}
    s = sorted(xs)

    def p(q: float) -> float:
        return s[min(len(s) - 1, int(q * len(s)))]
    return {"n": len(s), "median": median(s), "mean": mean(s), "p10": p(0.10),
            "p25": p(0.25), "p75": p(0.75), "p90": p(0.90), "min": s[0], "max": s[-1]}


def _pct(counter: Counter) -> dict:
    tot = sum(counter.values()) or 1
    return {k: round(100 * counter[k] / tot, 1) for k in sorted(counter)}


_DUR_NAME = {1.0: "whole", 0.75: "d-half", 0.5: "half", 0.375: "d-quarter", 0.25: "quarter",
             0.1875: "d-8th", 0.125: "8th", 0.0625: "16th", 0.03125: "32nd", 0.09375: "dd-8th"}


def currency_buckets(counter: Counter) -> dict[str, float]:
    """Collapse a duration histogram to weaver-legible note-value shares (%): the standard
    values, everything below a 16th pooled as 'sub16th' (ornament grains), the odd tied
    values as 'other'."""
    tot = sum(counter.values()) or 1
    agg: Counter = Counter()
    for d, c in counter.items():
        if d < SIXTEENTH - 1e-4:
            agg["sub16th"] += c
        elif d in _DUR_NAME:
            agg[_DUR_NAME[d]] += c
        else:
            agg["other"] += c
    return {k: round(100 * c / tot, 1)
            for k, c in sorted(agg.items(), key=lambda kv: -kv[1]) if c}


# --- one pass over the 15 sinfonias -------------------------------------------

@dataclass  # L022-exempt: mutable one-pass accumulator, field-appended during the scan
class Scan:
    tess: dict = None                 # role -> [per-piece mean midi]
    cell_beats: dict = None           # role -> [cell spans in beats]; '' key = pooled
    cell_notes: dict = None           # role -> [cell note-counts]
    rest_beats: dict = None           # role -> [rest lengths in beats]
    rest_pos: dict = None             # role -> Counter{beat position of rest start}
    cur: dict = None                  # role -> Counter{duration}
    attacks_beat: Counter = None      # pooled quarter-beat attack-count histogram
    attacks_16th: Counter = None      # pooled 16th attack-count histogram
    coincide: Counter = None          # pooled 16th attack-count among all-3-sounding slots
    sounding: Counter = None          # pooled sounding-at-attack histogram
    support: Counter = None           # pooled support-role identity
    tenure: dict = None               # role -> [support run-lengths in beats]
    switch: list = None               # [per-piece lead-switch rate]
    onsets_bar: dict = None           # role -> [per-piece onsets/bar]
    entries: list = None              # [(mid, n_entries, [gaps], [roles])]
    top_gaps: list = None
    bottom_gaps: list = None
    close_top: int = 0
    cross: int = 0
    pair_total: int = 0
    n: int = 0

    def __post_init__(self):
        self.tess = {r: [] for r in ROLES}
        self.cell_beats = {r: [] for r in list(ROLES) + [""]}
        self.cell_notes = {r: [] for r in list(ROLES) + [""]}
        self.rest_beats = {r: [] for r in list(ROLES) + [""]}
        self.rest_pos = {r: Counter() for r in ROLES}
        self.cur = {r: Counter() for r in ROLES}
        self.attacks_beat = Counter()
        self.attacks_16th = Counter()
        self.coincide = Counter()
        self.sounding = Counter()
        self.support = Counter()
        self.tenure = {r: [] for r in ROLES}
        self.switch = []
        self.onsets_bar = {r: [] for r in ROLES}
        self.entries = []
        self.top_gaps = []
        self.bottom_gaps = []


def scan(conn, ids: tuple[int, ...]) -> Scan:
    s = Scan()
    for mid in ids:
        mv = load_sinfonia(conn, mid)
        s.n += 1
        for role in ROLES:
            notes = mv.voices[role]
            s.tess[role].append(mv.means[role])
            for cell in cells(notes):
                beats = cell_span(cell) / BEAT
                s.cell_beats[role].append(beats)
                s.cell_beats[""].append(beats)
                s.cell_notes[role].append(len(cell))
                s.cell_notes[""].append(len(cell))
            for start, length in rests(notes):
                s.rest_beats[role].append(length / BEAT)
                s.rest_beats[""].append(length / BEAT)
                s.rest_pos[role][beat_position(start)] += 1
            s.cur[role] += currency(notes)
            s.onsets_bar[role].append(len(notes) / mv.bars)
        s.attacks_beat += attack_counts(mv.voices, mv.span, BEAT)
        s.attacks_16th += attack_counts(mv.voices, mv.span, SIXTEENTH)
        s.coincide += coincidence_all_sounding(mv.voices, mv.span)
        s.sounding += sounding_counts_at_attacks(mv.voices)
        s.support += support_identity(mv.voices, mv.span)
        for role, runs in support_tenure(mv.voices, mv.span).items():
            s.tenure[role] += runs
        sw = lead_switch_rate(bar_leads(mv.voices, mv.bars))
        if sw is not None:
            s.switch.append(sw)
        ents = subject_entries(mv.voices)
        gaps = [round(b[0] - a[0], 3) for a, b in zip(ents, ents[1:])]
        s.entries.append((mid, len(ents), gaps, [r for _, r in ents]))
        pr = pairing_at_attacks(mv.voices)
        s.top_gaps += pr.top_gaps
        s.bottom_gaps += pr.bottom_gaps
        s.close_top += pr.close_is_top
        s.cross += pr.crossings
        s.pair_total += pr.total
    return s


# --- report (the MEASURED tables) ---------------------------------------------

def _fmt_q(q: dict, nd: int = 2) -> str:
    if q["n"] != q["n"]:  # NaN
        return "(empty)"
    return (f"n={int(q['n'])} med={q['median']:.{nd}f} mean={q['mean']:.{nd}f} "
            f"p25={q['p25']:.{nd}f} p75={q['p75']:.{nd}f} p10={q['p10']:.{nd}f} "
            f"p90={q['p90']:.{nd}f}")


def report(s: Scan) -> None:
    print(f"\n### mine_sinfonia_weave -- {s.n} keyboard Sinfonias (BWV 787-801)\n")
    print("VALIDATION (must reproduce r3_5 / handoff):")
    for role in ("treble", "inner", "bass"):
        print(f"  tessitura {role:6} mean {mean(s.tess[role]):.1f}")
    print("  handoff: treble 73.3 inner 65.7 bass 53.3")

    print("\n**A1 CHOP -- cell length** (a cell = a voice's notes between rests)")
    for role in list(ROLES) + [""]:
        tag = role or "POOLED"
        print(f"  {tag:7} beats  {_fmt_q(quant(s.cell_beats[role]))}")
        print(f"  {tag:7} notes  {_fmt_q(quant([float(x) for x in s.cell_notes[role]]), 1)}")

    print("\n**A2 rest grammar**")
    print(f"  rest length (beats) POOLED  {_fmt_q(quant(s.rest_beats['']))}")
    for role in ROLES:
        print(f"    {role:6} {_fmt_q(quant(s.rest_beats[role]))}")
    print("  rest-start beat position (share, 1..4 in the bar):")
    for role in ROLES:
        print(f"    {role:6} {_pct(s.rest_pos[role])}")

    print("\n**A3 currency** (note-value share per voice)")
    for role in ROLES:
        print(f"    {role:6} {currency_buckets(s.cur[role])}")

    print("\n**B4/B6 weave -- attacks per slot** (how the block breaks up)")
    print(f"  attacks per 16th among ALL-3-SOUNDING slots {_pct(s.coincide)}  "
          f"(handoff: 3->14% 2->54% 1->26%)")
    print(f"  attacks per 16th (all slots) {_pct(s.attacks_16th)}")
    print(f"  attacks per QUARTER-note beat {_pct(s.attacks_beat)}  (coarse: reads as a block)")
    print(f"  voices SOUNDING at each attack {_pct(s.sounding)}  (handoff: 3->72% 2->26%)")

    print("\n**B4 support -- who holds/rests while two weave**")
    print(f"  support-role identity (of the non-attacker in 2-attack beats) {_pct(s.support)}")
    print("  support tenure (consecutive beats a voice does not attack):")
    for role in ROLES:
        print(f"    {role:6} {_fmt_q(quant([float(x) for x in s.tenure[role]]), 1)}")

    print("\n**B5 role rotation**")
    print(f"  lead-switch rate at bar boundaries: median {median(s.switch):.2f} "
          f"mean {mean(s.switch):.2f}  (handoff: ~0.50)")
    for role in ROLES:
        print(f"    onsets/bar {role:6} median {median(s.onsets_bar[role]):.1f}")
    ent_counts = [n for _, n, _, _ in s.entries]
    all_gaps = [g for _, _, gaps, _ in s.entries for g in gaps]
    print(f"  subject-head restatements/piece: median {median(ent_counts)} "
          f"(range {min(ent_counts)}-{max(ent_counts)}); inter-entry gap (whole notes) "
          f"{_fmt_q(quant(all_gaps))}")

    print("\n**B7 dynamic register pairing** (gaps by momentary pitch order, at 3-sounding attacks)")
    print(f"  TOP gap    {_fmt_q(quant([float(x) for x in s.top_gaps]), 1)}  (handoff med 7)")
    print(f"  BOTTOM gap {_fmt_q(quant([float(x) for x in s.bottom_gaps]), 1)}  (handoff med 12)")
    print(f"  close pair is the TOP pair in {100 * s.close_top / max(1, s.pair_total):.1f}% "
          f"of samples; voice CROSSINGS (pitch order != tessitura) "
          f"{100 * s.cross / max(1, s.pair_total):.1f}%")


# --- machine-readable grammar artefact (the weaver reads this) -----------------

def _q_yaml(xs: list[float], nd: int = 2) -> str:
    q = quant([float(x) for x in xs])
    if q["n"] != q["n"]:
        return "{n: 0}"
    return ("{n: %d, median: %.*f, mean: %.*f, p10: %.*f, p25: %.*f, p75: %.*f, "
            "p90: %.*f, min: %.*f, max: %.*f}") % (
        int(q["n"]), nd, q["median"], nd, q["mean"], nd, q["p10"], nd, q["p25"],
        nd, q["p75"], nd, q["p90"], nd, q["min"], nd, q["max"])


def _cdf_yaml(xs: list[float], edges: tuple[float, ...]) -> str:
    """Cumulative share at each bin edge -- the weaver samples cell length against this."""
    s = sorted(xs)
    n = len(s) or 1
    parts = [f"{e:g}: {sum(1 for x in s if x <= e) / n:.3f}" for e in edges]
    return "{" + ", ".join(parts) + "}"


def artifact_yaml(s: Scan, stamp: dict) -> str:
    tot_beat = sum(s.attacks_beat.values()) or 1
    tot_16 = sum(s.attacks_16th.values()) or 1
    tot_snd = sum(s.sounding.values()) or 1
    lines = [
        "# regenerate: .venv\\Scripts\\python.exe tools\\research\\mine_sinfonia_weave.py --db "
        "corpus\\canonical.db --write",
        "# The chop-and-weave grammar of Bach's 15 keyboard Sinfonias (BWV 787-801), for the",
        "# R5 dep-b weaver. Every number is measured; never yaml.dump. Companion report:",
        "# docs/Tier3_Design/nvoice_weave_grammar.md. Sibling: nvoice_r3_5_inner_voice_measurement.md.",
        "corpus_stamp:",
        f"  schema: {stamp['schema']}",
        f"  db_label: {stamp['db_label']}",
        f"  derivations: {stamp['derivations']}",
        f"population: {s.n}",
        "tessitura_mean_midi:   # static register identity (dynamic lead rotates, see rotation)",
    ]
    for role in ROLES:
        lines.append(f"  {role}: {mean(s.tess[role]):.1f}")
    lines += [
        "chop:",
        "  # a cell = a voice's contiguous notes between its rests.",
        "  cell_length_beats:",
    ]
    for role in list(ROLES) + [""]:
        lines.append(f"    {role or 'pooled'}: {_q_yaml(s.cell_beats[role])}")
    lines.append("  cell_length_beats_cdf: "
                 + _cdf_yaml(s.cell_beats[""], (0.5, 1, 1.5, 2, 3, 4, 6, 8, 12, 16)))
    lines.append("  cell_length_notes:")
    for role in list(ROLES) + [""]:
        lines.append(f"    {role or 'pooled'}: {_q_yaml(s.cell_notes[role], 1)}")
    lines += [
        "rest_grammar:",
        f"  length_beats_pooled: {_q_yaml(s.rest_beats[''])}",
        "  length_beats_by_role:",
    ]
    for role in ROLES:
        lines.append(f"    {role}: {_q_yaml(s.rest_beats[role])}")
    lines.append("  start_beat_position_share:   # 1..4 within the bar")
    for role in ROLES:
        lines.append(f"    {role}: {dict(_pct(s.rest_pos[role]))}")
    lines.append("currency_share:   # note-value % per voice (sub16th = ornament grains)")
    for role in ROLES:
        lines.append(f"  {role}: {currency_buckets(s.cur[role])}")
    tot_co = sum(s.coincide.values()) or 1
    lines += [
        "weave:",
        "  # THE CORE: the weave lives at the 16th grid. At a quarter-note beat the texture",
        "  # reads as a block (3 attack in 54%); at the 16th, three co-sounding voices rarely",
        "  # attack together -- one holds while two weave. Stagger cell onsets to this.",
        f"  coincident_attacks_per_16th_all_sounding: {_pct(s.coincide)}   # 0/1/2/3 attacking",
        f"  full_3voice_block_share_16th: {round(100 * s.coincide[3] / tot_co, 1)}",
        f"  attacks_per_16th_all_slots: {_pct(s.attacks_16th)}",
        f"  attacks_per_quarter_note_beat: {_pct(s.attacks_beat)}   # coarse; reads as a block",
        f"  voices_sounding_at_attack: {_pct(s.sounding)}",
        "  support_role_identity: " + str(dict(_pct(s.support)))
        + "   # who holds/rests when two weave",
        "  support_tenure_beats:",
    ]
    for role in ROLES:
        lines.append(f"    {role}: {_q_yaml(s.tenure[role], 1)}")
    lines += [
        "rotation:",
        f"  lead_switch_rate_at_bar: {{median: {median(s.switch):.2f}, mean: {mean(s.switch):.2f}}}",
        "  onsets_per_bar_median:",
    ]
    for role in ROLES:
        lines.append(f"    {role}: {median(s.onsets_bar[role]):.1f}")
    ent_counts = [n for _, n, _, _ in s.entries]
    all_gaps = [g for _, _, gaps, _ in s.entries for g in gaps]
    lines += [
        f"  subject_head_restatements_per_piece: {{median: {median(ent_counts)}, "
        f"min: {min(ent_counts)}, max: {max(ent_counts)}}}",
        f"  inter_entry_gap_whole_notes: {_q_yaml(all_gaps)}",
        "pairing:   # gaps by momentary pitch order at 3-sounding attacks",
        f"  top_gap_semitones: {_q_yaml(s.top_gaps, 1)}",
        f"  bottom_gap_semitones: {_q_yaml(s.bottom_gaps, 1)}",
        f"  close_pair_is_top_share: {round(100 * s.close_top / max(1, s.pair_total), 1)}",
        f"  voice_crossing_share: {round(100 * s.cross / max(1, s.pair_total), 1)}",
    ]
    _ = (tot_beat, tot_16, tot_snd)  # _pct recomputes shares; these guard the empty case
    return "\n".join(lines) + "\n"


def _write_artifact(s: Scan, stamp: dict) -> None:
    out = Path(mined_dir("sinfonias")) / "weave_grammar.yaml"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(artifact_yaml(s, stamp), encoding="utf-8")
    print(f"\nwrote {out}  (population {s.n})")


# --- CLI ----------------------------------------------------------------------

def _opt(argv: list[str], flag: str, default=None):
    return argv[argv.index(flag) + 1] if flag in argv else default


def main(argv: list[str]) -> int:
    db = _opt(argv, "--db", _DEFAULT_DB)
    conn = open_ro(db)
    require_current_interpret(conn, db)
    stamp = to_json(stamp_of(conn, db))
    s = scan(conn, sinfonia_ids(conn, db))
    report(s)
    if "--write" in argv:
        _write_artifact(s, stamp)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

