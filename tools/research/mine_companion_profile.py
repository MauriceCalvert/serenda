# lawcheck: M008 analysis tool -- the companion weak-slot profile instrument: per-voice-bar slot reading, clustered intervals, the 2-voice comparison and the per-metre verdict are one measurement read together
"""mine_companion_profile -- may prelude3's companion rhythm use the 2-voice peer profile?

Design: docs/Tier3_Design/prelude_voices.md revision 4 -- sec 4.6 "Weak onsets" (a secondary's per-slot coins come
"from the 3-voice companion profile if it lies inside the 2-voice profile's sampling interval, else a mined companion
profile. A metre is admitted only above 100 bars"; the floor is analysis.device.peer_currency_profile.MIN_PROFILE_BARS,
which admits AT 100), sec 4.2 (N=4: pooled 3v+4v), R10
(prelude3 metres), sec 10 S0. Stages data/mined/nvoice/companion_profile/ (companion_profile.yaml, provenance.json).

POPULATIONS (tools/research/nvoice_corpus.py): fig13 (3v, R2); fig4_solo_clean (4v texture population, R2); their pool;
prel2fig (N=2 CONTROL through the same code: does this definition reproduce the 2-voice peer profile at N=2?);
trusted4 (4v register/harmony population: a labelled SENSITIVITY count, outside R2's texture ruling, no verdict).

REFERENCE: data/mined/_corpus/peer_rhythm.yaml through HEAD's own validated loader
(planner.peer_rhythm_table.load_peer_rhythm_table). The floor is HEAD's (peer_currency_profile.MIN_PROFILE_BARS). The
metre list is HEAD's prelude palette before the close filter (brief_resolver_metre.metre_palette over
data/genres/prelude.yaml), plus every metre the populations state.

`DEFINITIONS`, `VERDICT_RULE` and `PREREGISTERED` were written before the first run. The design gives one band this
tool can check (sec 10 S0: prel2fig C density p50 7.5-8.5 attacks per whole note); every other expectation is this
tool's INFERENCE and is reported, never tuned. F1-F6 are STAMPED in the artefact (`preregistered_outcomes`), each
read back off the record the run built, and every REFUTED one also enters `negative_results`.

THE FLOOR'S UNIT (sec 10 S0 defect). `VERDICT_RULE` counts distinct secondary-C (movement, bar) pairs; R10's own
evidence counted the population's MOVEMENT bars in the metre (sec 3.5: fig13 4/4 97, 3/4 97, 2/4 119), and the
per-slot RATE's denominator is neither -- it is secondary-C VOICE-bars, which exceed bars at N=4. The registered
verdict is left exactly as registered; `verdicts[metre].floor_units` states all three units for all three
candidate pooled populations (fig13 alone, fig13+fig4_solo_clean, fig13+trusted4) with the R10(b) agreement check
against fig13 for each, and R10 chooses the unit and the population. This tool chooses neither.

THE RULED READING (R10, 2026-09-17: fig13 + trusted4, the floor in movement bars). The ruled pool's candidate
block in `floor_units` also records what S2's companion rhythm draws from: its secondary-C profile (per-slot
rates, Wilson intervals, jackknife) and its per-piece densities. `verdicts[metre].ruled` is staged only at the
metre R10(a) ruled ({4/4}) and is a POINTER to that block -- pool, unit, ruling and the verdict read off it -- never
a second copy; at any other metre nothing was ruled, so nothing is staged as ruled. It records the ruling; it
does not re-decide it, and the registered `verdict` beside it is untouched.

  .venv\\Scripts\\python.exe tools\\research\\mine_companion_profile.py --db D:\\projects\\serenda\\corpus\\canonical.db
"""
from __future__ import annotations

import argparse
import collections
import math
import statistics
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any, Mapping, Sequence

import yaml

from analysis.device.peer_currency_profile import MIN_PROFILE_BARS as PROFILE_FLOOR_BARS  # the one floor, sec 4.6
from brief.brief_formation_keys import project_formation_keys
from brief.brief_resolver_metre import metre_palette
from composition_model import get_model
from driver_scoring import GENRES_DIR
from planner.peer_rhythm_source import PEER_RHYTHM_REFUSALS_PATH, PEER_RHYTHM_TABLE_PATH
from planner.peer_rhythm_table import load_peer_rhythm_table
from theory.metre import has_half_bar, is_strong_beat_onset

import nvoice_corpus as nc
from nvoice_rank import CLASS_PRINCIPAL, CLASS_SECONDARY, principal_rank
from texture_grammar_stats import QUANTILES_DEFAULT, quantiles   # A007: ONE quantile definition for every S0 tool

TOPIC = "companion_profile"
OUTPUT_FILE = "companion_profile.yaml"
PRELUDE_GENRE_FILE = "prelude.yaml"
PALETTE_MODE = "major"            # read only by the close filter, which final_surface=None switches off
CLASS_ALL = "all"
CLASSES = (CLASS_PRINCIPAL, CLASS_SECONDARY, CLASS_ALL)
Z_95 = 1.96
VERDICT_2V = "2v_profile"
VERDICT_POOLED = "pooled_3v_4v_profile"
VERDICT_NEITHER = "neither"
ROUND = 4
MEDIAN = 0.5
P50_AT = QUANTILES_DEFAULT.index(MEDIAN)   # throws if the shared quantile list stops stating the median

# --- the floor's UNIT (sec 10 S0 defect: the tool's unit is not R10's evidence unit) ------------------------------
RANK_TOP = "top"
RANK_BASS = "bass"
UNIT_VOICE_BARS = "secondary_c_voice_bars"
UNIT_BARS = "secondary_c_bars"            # the unit VERDICT_RULE was registered on, and `verdicts` still reports
UNIT_MOVEMENT_BARS = "movement_bars"      # the unit R10's evidence counted (sec 3.5)
FLOOR_UNITS = (UNIT_VOICE_BARS, UNIT_BARS, UNIT_MOVEMENT_BARS)
# The pooled populations R10 could name. R2 rules fig4_solo_clean the 4-voice TEXTURE population; trusted4 is the
# register/harmony population, which R10(b)'s own wording ("a pooled 3v+4v TRUSTED keyboard population") reaches.
CANDIDATE_POOLS: Mapping[str, tuple[str, ...]] = {
    "fig13": ("fig13",),
    "fig13_plus_fig4_solo_clean": ("fig13", "fig4_solo_clean"),
    "fig13_plus_trusted4": ("fig13", "trusted4")}
FIG13 = "fig13"
PREL2FIG = "prel2fig"
# --- the RULED reading (R10, 2026-09-17; prelude_voices.md sec 9 ruling 2): the pool and unit R10 named -----------
RULED_POOL = "fig13_plus_trusted4"
RULED_UNIT = UNIT_MOVEMENT_BARS
RULING = "R10 2026-09-17 (prelude_voices.md sec 9 ruling 2)"
RULED_METRES = ("4/4",)   # R10(a): prelude3 in {4/4} (prelude4 too, second-set ruling 3); no other metre was ruled
PIECE_DENSITY = ("per movement of the ruled pool, the MEDIAN attacks per whole note (a 4/4 bar: attacks per bar) over "
                 "its secondary-C voice-bars in the metre; a piece's draw value, as a peer density is one median per "
                 "movement (peer_rhythm.yaml `density_population`)")

# --- the pre-registered expectations, evaluated in `preregistered_outcomes` ---------------------------------------
DENSITY_BAND_PREL2FIG_C_P50 = (7.5, 8.5)   # sec 10 S0 prediction (F4): prel2fig C density p50, attacks/whole note
DENSITY_P50_FIG13_TOP_RUNNER: Mapping[str, float] = {"inner1": 5.33, RANK_BASS: 6.67}   # sec 3.2's wf3 quote (F5)
F2_PREDICTED_METRE = "4/4"                 # F2 names the one palette metre the pooled count was to clear
F3_EMPTY_METRES = ("2/2", "3/8")           # F3: sec 3.2's metre table carries no 3-voice bars in these
F6_CONTROL_METRE = "4/4"                   # F6: the N=2 control metre whose literal test was predicted to fail
OUTCOME_HOLDS = "HOLDS"
OUTCOME_REFUTED = "REFUTED"

# What changed since the first staged run (sec 10 S0 defects). No measured value moved: every entry is a new
# reading beside the registered one, or a label. Recorded in provenance.json, beside the corpus stamp.
RESTAGE_NOTES: tuple[str, ...] = (
    "2026-09-17 re-stage, sec 10 S0 defects. NO measured value changed.",
    "ADDED verdicts[metre].floor_units: the floor counted in all three units (secondary_c_voice_bars, "
    "secondary_c_bars, movement_bars) for all three candidate pooled populations (fig13, fig13+fig4_solo_clean, "
    "fig13+trusted4), each with the verdict that unit gives and the R10(b) agreement check against fig13. The "
    "registered `verdict`/`secondary_c_bars` fields are unchanged; R10 chooses the unit and the population.",
    "ADDED preregistered_outcomes: F1-F6 stamped, each read back off the record (F1 HOLDS, F2 REFUTED -- the "
    "pooled count clears 3/4, not the predicted 4/4 -- F3-F6 HOLD). F4's DENSITY_BAND_PREL2FIG_C_P50 was never "
    "evaluated before and now is, against a new pooled-C density row.",
    "ADDED populations[*].density_attacks_per_whole_note_pooled_c: the pooled-over-cells reading F4 is judged on.",
    "ADDED negative_results entries: every metre and candidate population where the floor UNIT moves the verdict, "
    "and every REFUTED pre-registered expectation.",
    "RELABELLED the `reason` strings: 'secondary-C bars' / 'pooled 3v+4v' -> the unit's own name, because the "
    "count's unit and pooled population are now both variable. Same rule, same counts, same verdicts.",
    "REMOVED the local QUANTILES / quantiles() duplication: both now come from texture_grammar_stats (identical "
    "linear-interpolation definition and 2-place rounding, so every quantile is byte-identical).",
    "2026-09-23 re-stage: the 2026-09-17 file predated two changes on master. (1) The reference peer_rhythm.yaml "
    "is the #0523 re-mine (solo strings refused; reference bars 3/4 3949, 4/4 2916, 6/8 792, 12/8 517), so every "
    "vs_2v_peer interval row moved. (2) 3/4 and 3/8 are accented on the downbeat alone (#0476, 086ab6a00), so 3/4 "
    "has 11 weak slots, not 10. Every pre-registered outcome (F1 HOLDS, F2 REFUTED, F3-F6 HOLD), every movement-bar "
    "and secondary-C count, and the fig13 agreement the R10 ruling rests on are unchanged.",
    "2026-09-25 re-stage, on the live (2026-09-23 Stage-0) corpus, for S2. ADDED what a plan draws from to R10's "
    "ruled pool's candidate block (floor_units.candidates.fig13_plus_trusted4: `profile`, its secondary-C per-slot "
    "rates, Wilson 95% and jackknife, and `per_piece_density`) at every metre, and verdicts['4/4'].ruled, a pointer "
    "to that block in movement bars at the one metre R10(a) ruled. The registered verdict and every value staged "
    "before are untouched; the corpus stamp and the movement ids in provenance move with the rebuild (movements "
    "are compared by catalogue triple).")

DEFINITIONS: Mapping[str, str] = {
    "voice_bar": "bar index b in 0..n_bars-2 (the last bar is the close) with exactly one R1 runner; each non-runner "
                 "rank is one voice-bar. Principal = the register bass unless it runs, else the top; secondaries = "
                 "the rest. A voice-bar enters a profile only in role C (nvoice_corpus: not R, R', H or T).",
    "slots": "the bar's 16th slots; a C voice-bar attacks slot s when it has an onset exactly on it (1e-6 whole "
             "notes). Off-grid onsets are dropped and counted, as the 2-voice mine drops them.",
    "weak_slots": "slots that are neither a strong beat (theory.metre.is_strong_beat_onset) nor a chord-window start "
                  "(the bar start, and the half bar where theory.metre.has_half_bar): sec 4.6's articulation grain "
                  "owns those; the per-slot coins own the rest.",
    "rate": "per slot, attacked voice-bars / voice-bars, pooled over the population's pieces in the metre.",
    "intervals": "Wilson 95% on the voice-bar binomial; and a piece-cluster jackknife SE (delete one movement), "
                 "reported only where >= 2 movements contribute.",
    "floor_count": "the count gated against extract_peer_rhythm's 100-bar floor. THREE UNITS are staged side by "
                   "side, because the unit this tool counts is not the unit R10's evidence counted (sec 10 S0 "
                   "defect): `secondary_c_voice_bars` = C voice-bars of the class, the RATE's own denominator (at "
                   "N=3 one secondary per bar, at N=4 up to two); `secondary_c_bars` = distinct (movement, bar) "
                   "pairs carrying at least one such voice-bar, equal to voice-bars at N=3; `movement_bars` = the "
                   "population's movement bars in the metre, the unit R10's evidence counted and sec 3.5 quotes "
                   "(fig13 4/4 97, 3/4 97, 2/4 119, 12/8 72, 9/8 62, 6/8 29). The registered VERDICT_RULE reads "
                   "`secondary_c_bars` and `verdicts[metre].verdict` still states exactly that; every unit's "
                   "verdict for every candidate pooled population is stated beside it under `floor_units`, and "
                   "R10 chooses the unit AND the population (ruling owed). This tool chooses neither.",
    "density": "attacks per whole note of a C voice-bar (onsets / bar length), p10/50/90, by runner seat and rank: "
               "the wf3 m3_artic reading sec 3.2 and sec 3.5 quote.",
}
VERDICT_RULE = (
    "Per palette metre, on the SECONDARY class (the principal keeps stamp_peer_grammar, sec 4.6): 2v_profile when "
    "fig13's secondary-C bars reach the floor AND every weak-slot rate lies inside the 2-voice profile's Wilson 95% "
    "interval (sec 4.6's literal test); else pooled_3v_4v_profile when fig13 + fig4_solo_clean secondary-C bars reach "
    "the floor; else neither. The cluster-aware difference count and the pooled-vs-2v comparison are reported beside "
    "and do not change the verdict.")
PREREGISTERED: Mapping[str, str] = {
    "F1": "fig13 secondary-C bars fall below the 100-bar floor in every palette metre (INFERENCE).",
    "F2": "the pooled 3v+4v secondary-C count reaches the floor in at most one palette metre, 4/4 (INFERENCE).",
    "F3": "2/2 and 3/8 carry no 3-voice bars at all (sec 3.2's metre table has neither).",
    "F4": "DESIGN BAND (sec 10 S0): prel2fig C density p50 7.5-8.5 attacks per whole note.",
    "F5": "fig13 C density under a top runner reproduces sec 3.2: mid p50 5.33, bass p50 6.67.",
    "F6": "the literal test fails for the prel2fig CONTROL in 4/4: a ~3000-bar Wilson interval is narrower than a "
          "definition difference, so the literal test cannot separate N from definition (INFERENCE).",
}
# F1 and F2 were registered in the unit this tool counts. They are evaluated in THAT unit -- a pre-registered
# outcome is never re-read in a unit chosen after the run -- and the movement-bar reading is reported beside it.
PREREGISTERED_UNIT: Mapping[str, str] = {"F1": UNIT_BARS, "F2": UNIT_BARS}


# --- reading one population -------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class SlotGrid:
    metre: str
    slots: int
    weak: tuple[int, ...]


def metre_text(num: int, den: int) -> str:
    """The one spelling of a metre in this tool: a grid, a piece and a reference all key on it."""
    return f"{num}/{den}"


def slot_grid(num: int, den: int) -> SlotGrid:
    """The bar's 16th slots and which of them are weak (HEAD theory.metre positions)."""
    span = Fraction(num, den) / Fraction(nc.SIXTEENTH)
    assert span.denominator == 1, f"slot_grid: {num}/{den} is not expressible on the 16th grid"
    metre = (num, den)
    windows = {Fraction(0)} | ({Fraction(num, den) / 2} if has_half_bar(metre=metre) else set())
    strong = {Fraction(i) * Fraction(nc.SIXTEENTH) for i in range(int(span))
              if is_strong_beat_onset(onset=Fraction(i) * Fraction(nc.SIXTEENTH), metre=metre)}
    grain = windows | strong
    weak = tuple(i for i in range(int(span)) if Fraction(i) * Fraction(nc.SIXTEENTH) not in grain)
    return SlotGrid(metre=metre_text(num, den), slots=int(span), weak=weak)


def movement_bars(pieces: Sequence[nc.NVoicePiece], metre: str) -> int:
    """R10's evidence unit: the population's MOVEMENT bars in the metre. sec 3.5 quotes fig13's per-metre counts
    (4/4 97, 3/4 97, 2/4 119, 12/8 72, 9/8 62, 6/8 29), and they sum to the population's own design_bars."""
    return sum(p.n_bars for p in pieces if metre_text(p.time_num, p.time_den) == metre)


def slot_set(onsets: Sequence[float], start: float, slots: int) -> tuple[frozenset[int], int]:
    """(slots attacked, onsets off the 16th grid) for one voice-bar."""
    hit, off_grid = set(), 0
    for onset in onsets:
        index = round((onset - start) / nc.SIXTEENTH)
        on_grid = abs(onset - start - index * nc.SIXTEENTH) < nc.EPS and 0 <= index < slots
        hit |= {index} if on_grid else set()
        off_grid += not on_grid
    return frozenset(hit), off_grid


@dataclass(frozen=True)
class VoiceBarRead:
    key: nc.MovementKey
    metre: str
    bar: int
    runner_seat: str
    rank_name: str
    klass: str
    role: str
    slots: frozenset[int]
    off_grid: int
    onsets: int
    density: float     # attacks per whole note


def rank_name(rank: int, voices: int) -> str:
    if rank == 0:
        return RANK_TOP
    return RANK_BASS if rank == voices - 1 else f"inner{rank}"


def read_piece(piece: nc.NVoicePiece) -> list[VoiceBarRead]:
    """Every non-runner voice-bar of a lone-runner bar, its slot set and its density. The LAST bar is the close
    and is never read, so a piece contributes at most n_bars - 1 bars to any profile."""
    grid = slot_grid(piece.time_num, piece.time_den)
    voices = len(piece.voices)
    out = []
    for bar in range(piece.n_bars - 1):
        runner = piece.lone_runner(bar)
        if runner is None:
            continue
        principal = principal_rank(runner, voices)   # sec 4.4's rule, from its ONE home (nvoice_rank)
        start, _ = piece.bar_span(bar)
        for rank in (r for r in range(voices) if r != runner):
            cell = piece.bars[bar][rank]
            slots, off_grid = slot_set(cell.onsets, start, grid.slots)
            out.append(VoiceBarRead(
                key=piece.key, metre=grid.metre, bar=bar, runner_seat=rank_name(runner, voices),
                rank_name=rank_name(rank, voices), klass=CLASS_PRINCIPAL if rank == principal else CLASS_SECONDARY,
                role=cell.role, slots=slots, off_grid=off_grid, onsets=len(cell.onsets),
                density=len(cell.onsets) / piece.bar_len))  # lawcheck: L028 attacks per whole note is the density UNIT the design quotes (sec 3.2, 3.5): a measurement, never a decision
    return out


# --- profiles ------------------------------------------------------------------------------------------------------------

def wilson(hits: int, n: int) -> tuple[float, float]:
    assert n > 0 and 0 <= hits <= n, f"wilson: {hits}/{n} is not a proportion over a non-empty sample"
    p = hits / n
    centre = (p + Z_95 ** 2 / (2 * n)) / (1 + Z_95 ** 2 / n)
    half = Z_95 * math.sqrt(p * (1 - p) / n + Z_95 ** 2 / (4 * n * n)) / (1 + Z_95 ** 2 / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def jackknife_se(per_piece: Mapping[nc.MovementKey, tuple[int, int]]) -> float | None:
    """Delete-one-movement SE of the pooled rate; None under two contributing movements."""
    live = {k: v for k, v in per_piece.items() if v[1] > 0}
    if len(live) < 2:
        return None
    hits, n = sum(v[0] for v in live.values()), sum(v[1] for v in live.values())
    leave = [(hits - h) / (n - m) for h, m in live.values() if n - m > 0]
    if len(leave) < 2:
        return None
    mean = sum(leave) / len(leave)
    return math.sqrt((len(leave) - 1) / len(leave) * sum((x - mean) ** 2 for x in leave))


@dataclass(frozen=True)
class Profile:
    metre: str
    klass: str
    voice_bars: int
    bars: int
    movements: int
    rates: tuple[float, ...]
    wilson: tuple[tuple[float, float], ...]
    jackknife: tuple[float | None, ...]
    weak: tuple[int, ...]
    off_grid_share: float | None

    def weak_attacks_per_bar(self) -> float:
        return sum(self.rates[i] for i in self.weak)


def profile(reads: Sequence[VoiceBarRead], grid: SlotGrid, klass: str) -> Profile | None:
    cell = [r for r in reads if r.metre == grid.metre and r.role == nc.ROLE_COMPANION
            and (klass == CLASS_ALL or r.klass == klass)]
    if not cell:
        return None
    rates, intervals, jack = [], [], []
    for slot in range(grid.slots):
        per_piece: dict[nc.MovementKey, list[int]] = collections.defaultdict(lambda: [0, 0])
        for r in cell:
            per_piece[r.key][0] += slot in r.slots
            per_piece[r.key][1] += 1
        hits = sum(1 for r in cell if slot in r.slots)
        rates.append(hits / len(cell))
        intervals.append(wilson(hits, len(cell)))
        jack.append(jackknife_se({k: (v[0], v[1]) for k, v in per_piece.items()}))
    onsets = sum(r.onsets for r in cell)
    return Profile(metre=grid.metre, klass=klass, voice_bars=len(cell), bars=len({(r.key, r.bar) for r in cell}),
                   movements=len({r.key for r in cell}), rates=tuple(rates), wilson=tuple(intervals),
                   jackknife=tuple(jack), weak=grid.weak,
                   off_grid_share=sum(r.off_grid for r in cell) / onsets if onsets else None)


@dataclass(frozen=True)
class Reference:
    metre: str
    bars: int
    rates: tuple[float, ...]


@dataclass(frozen=True)
class Comparison:
    weak_slots: int
    outside_2v_wilson: tuple[int, ...]        # weak slots whose rate lies outside the 2-voice Wilson 95% interval
    distinguishable: tuple[int, ...] | None   # weak slots whose difference exceeds Z x the combined SE (None: no jackknife)
    weak_attacks_per_bar: tuple[float, float]


def compare(comp: Profile, ref: Reference) -> Comparison:
    """Weak slots only (sec 4.6): the literal inside-the-interval test, and the cluster-aware difference beside it."""
    assert comp.metre == ref.metre, f"compare: {comp.metre} profile against a {ref.metre} reference"
    assert len(comp.rates) == len(ref.rates), (
        f"compare: {comp.metre} has {len(comp.rates)} slots but the reference has {len(ref.rates)}; one grid, one metre")
    assert ref.bars > 0 and all(0.0 <= r <= 1.0 for r in ref.rates), f"compare: malformed {ref.metre} reference"
    outside, distinct, known = [], [], True
    for slot in comp.weak:
        lo, hi = wilson(round(ref.rates[slot] * ref.bars), ref.bars)
        outside += [slot] if not lo <= comp.rates[slot] <= hi else []
        se_ref = math.sqrt(ref.rates[slot] * (1 - ref.rates[slot]) / ref.bars)
        jack = comp.jackknife[slot]
        known = known and jack is not None
        distinct += [slot] if jack is not None and abs(comp.rates[slot] - ref.rates[slot]) > Z_95 * math.hypot(jack, se_ref) else []
    return Comparison(weak_slots=len(comp.weak), outside_2v_wilson=tuple(outside),
                      distinguishable=tuple(distinct) if known else None,
                      weak_attacks_per_bar=(round(comp.weak_attacks_per_bar(), ROUND),
                                            round(sum(ref.rates[i] for i in comp.weak), ROUND)))


def verdict(*, n3: int, n_pool: int, inside: bool | None, floor: int, unit: str = UNIT_BARS) -> tuple[str, str]:
    """VERDICT_RULE for one metre: (verdict, reason). `inside` is None when fig13 has no secondary-C profile.
    `unit` names the counting unit in the reason ONLY -- the rule itself is the registered one, whatever unit the
    counts were taken in, so a unit can never move a verdict except through the counts it produces."""
    assert n3 >= 0 and n_pool >= n3 and floor > 0, f"verdict: counts n3={n3}, n_pool={n_pool}, floor={floor} are inconsistent"
    assert unit in FLOOR_UNITS, f"verdict: {unit!r} is not one of {list(FLOOR_UNITS)}"
    if n3 >= floor and inside:
        return VERDICT_2V, f"fig13 {unit} {n3} >= {floor} and every weak slot inside the 2-voice interval"
    tested = (f"fig13 {unit} {n3} >= {floor} but weak slots fall outside the 2-voice interval" if n3 >= floor
              else f"fig13 {unit} {n3} < {floor}: the 2-voice comparison is undecidable")
    if n_pool >= floor:
        return VERDICT_POOLED, f"{tested}; pooled {unit} {n_pool} >= {floor}"
    return VERDICT_NEITHER, f"{tested}; pooled {unit} {n_pool} < {floor}"


# --- records ----------------------------------------------------------------------------------------------------------------

def profile_record(p: Profile | None) -> dict[str, object] | None:
    if p is None:
        return None
    return {"voice_bars": p.voice_bars, "bars": p.bars, "movements": p.movements, "weak_slots": list(p.weak),
            "rates": [round(r, ROUND) for r in p.rates],
            "wilson95": [[round(lo, ROUND), round(hi, ROUND)] for lo, hi in p.wilson],
            "jackknife_se": [None if j is None else round(j, ROUND) for j in p.jackknife],
            "weak_attacks_per_bar": round(p.weak_attacks_per_bar(), ROUND),
            "off_grid_onset_share": None if p.off_grid_share is None else round(p.off_grid_share, ROUND)}


def comparison_record(c: Comparison | None) -> dict[str, object] | None:
    if c is None:
        return None
    return {"weak_slots": c.weak_slots, "outside_2v_wilson95": list(c.outside_2v_wilson),
            "inside_2v_on_every_weak_slot": not c.outside_2v_wilson,
            "cluster_distinguishable": None if c.distinguishable is None else list(c.distinguishable),
            "weak_attacks_per_bar_companion_vs_2v": list(c.weak_attacks_per_bar)}


def role_counts(reads: Sequence[VoiceBarRead], metre: str) -> dict[str, dict[str, int]]:
    out: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for r in (r for r in reads if r.metre == metre):
        out[r.klass][r.role] += 1
    return {k: dict(sorted(v.items())) for k, v in sorted(out.items())}


def density_cell(runner_seat: str, rank: str, role: str) -> str:
    """The density table's cell key, spelled once (F5 reads two of these back)."""
    return f"{runner_seat}/{rank}/{role}"


def density_table(reads: Sequence[VoiceBarRead]) -> dict[str, object]:
    cells: dict[str, list[float]] = collections.defaultdict(list)
    for r in reads:
        cells[density_cell(r.runner_seat, r.rank_name, r.role)].append(r.density)
    return {k: {"n": len(v), "q10_50_90": quantiles(v)} for k, v in sorted(cells.items())}


def metres_of(pieces: Sequence[nc.NVoicePiece]) -> set[tuple[int, int]]:
    return {(p.time_num, p.time_den) for p in pieces}


def population_block(reads: Sequence[VoiceBarRead], grids: Sequence[SlotGrid],
                     refs: Mapping[str, Reference]) -> dict[str, object]:
    companions = [r for r in reads if r.role == nc.ROLE_COMPANION]
    out: dict[str, object] = {
        "density_attacks_per_whole_note": density_table(companions),
        # Pooled over every runner seat and rank: the reading F4's design band is stated against.
        "density_attacks_per_whole_note_pooled_c": {"n": len(companions),
                                                    "q10_50_90": quantiles([r.density for r in companions])}}
    for grid in grids:
        profiles = {k: profile(reads, grid, k) for k in CLASSES}
        ref = refs.get(grid.metre)
        out[grid.metre] = {
            "roles_of_non_runner_voice_bars": role_counts(reads, grid.metre),
            "profiles": {k: profile_record(p) for k, p in profiles.items()},
            "vs_2v_peer": {k: comparison_record(compare(p, ref) if p is not None and ref is not None else None)
                           for k, p in profiles.items()}}
    return out


def agreement(a: Profile | None, b: Profile | None) -> list[int] | None:
    """Weak slots where two companion profiles differ beyond Z x their combined jackknife SE (R10(b)'s "agrees with
    the figural subset"); None when either side is missing or has no cluster interval on some weak slot."""
    if a is None or b is None:
        return None
    assert a.metre == b.metre and len(a.rates) == len(b.rates), f"agreement: {a.metre} against {b.metre}; one grid"
    if any(a.jackknife[i] is None or b.jackknife[i] is None for i in a.weak):
        return None
    return [i for i in a.weak if abs(a.rates[i] - b.rates[i]) > Z_95 * math.hypot(a.jackknife[i], b.jackknife[i])]


FLOOR_UNITS_NOTE = (
    "`verdicts[metre].verdict` above is the REGISTERED rule read in the registered unit (secondary_c_bars, "
    "fig13 + fig4_solo_clean) and is left exactly as it was measured. R10's own evidence counted MOVEMENT bars "
    "(sec 3.5 quotes fig13 4/4 97, 3/4 97, 2/4 119), and the rate's own denominator is VOICE-bars, so all three "
    "units are counted here for all three candidate pooled populations, each with the R10(b) agreement check "
    "against fig13. R10 chooses the unit and the population; this tool chooses neither and states every reading.")


def counts_in_units(pooled: Profile | None, pieces: Sequence[nc.NVoicePiece], metre: str) -> dict[str, int]:
    """One population's floor count in every unit: the rate's voice-bars, the distinct (movement, bar) pairs the
    registered rule reads, and the movement bars R10's evidence counted."""
    return {UNIT_VOICE_BARS: 0 if pooled is None else pooled.voice_bars,
            UNIT_BARS: 0 if pooled is None else pooled.bars,
            UNIT_MOVEMENT_BARS: movement_bars(pieces, metre)}


def candidate_block(*, grid: SlotGrid, pool_names: Sequence[str], fig13: Profile | None,
                    reads: Mapping[str, Sequence[VoiceBarRead]], pieces: Mapping[str, Sequence[nc.NVoicePiece]],
                    inside: bool | None, drawn: bool) -> dict[str, object]:
    """One candidate pooled population at one metre: its count in every unit, whether each clears the floor, the
    verdict each unit gives, and whether the pooled profile agrees with fig13 slot by slot (R10(b)'s test). The
    DRAWN pool (R10's, `RULED_POOL`) also records what a plan draws from, which no other candidate needs: its
    secondary-C profile (per-slot rates, Wilson intervals, jackknife) and its per-piece densities."""
    added = [n for n in pool_names if n != FIG13]
    pool_reads = [r for n in pool_names for r in reads[n]]
    pooled = profile(pool_reads, grid=grid, klass=CLASS_SECONDARY)
    counts = counts_in_units(pooled, [p for n in pool_names for p in pieces[n]], grid.metre)
    fig13_counts = counts_in_units(fig13, pieces[FIG13], grid.metre)
    verdicts = {}
    for unit in FLOOR_UNITS:
        name, reason = verdict(n3=fig13_counts[unit], n_pool=counts[unit], inside=inside,
                               floor=PROFILE_FLOOR_BARS, unit=unit)
        verdicts[unit] = {"verdict": name, "reason": reason}
    block = {
        "populations": list(pool_names),
        "counts": counts, "fig13_counts": fig13_counts,
        "clears_floor": {unit: counts[unit] >= PROFILE_FLOOR_BARS for unit in FLOOR_UNITS},
        "movements": {n: len({r.key for r in reads[n] if r.metre == grid.metre and r.role == nc.ROLE_COMPANION
                              and r.klass == CLASS_SECONDARY}) for n in pool_names},
        "verdict_by_unit": verdicts,
        "weak_slots_disagreeing_pooled_vs_fig13": agreement(fig13, pooled),
        "weak_slots_disagreeing_added_vs_fig13": (
            None if not added else agreement(fig13, profile([r for n in added for r in reads[n]], grid,
                                                            CLASS_SECONDARY)))}
    if not drawn:
        return block
    densities = piece_densities(pool_reads, metre=grid.metre)
    return {**block, "profile": profile_record(pooled),
            "per_piece_density": {"definition": PIECE_DENSITY, "pieces": len(densities),
                                  "q10_50_90": quantiles([row["density"] for row in densities]), "rows": densities}}


def piece_densities(reads: Sequence[VoiceBarRead], metre: str) -> list[dict[str, object]]:
    """PIECE_DENSITY: one row per movement with a secondary-C voice-bar in the metre."""
    by: dict[nc.MovementKey, list[float]] = collections.defaultdict(list)
    for r in reads:
        if r.metre == metre and r.role == nc.ROLE_COMPANION and r.klass == CLASS_SECONDARY:
            by[r.key].append(r.density)
    return [{"movement": key.as_triple(), "voice_bars": len(values), "density": round(statistics.median(values), ROUND)}
            for key, values in sorted(by.items())]


def ruled_block(floor_units: Mapping[str, Any]) -> dict[str, object]:
    """R10's ruled reading at a metre it ruled (`RULED_METRES`): a POINTER to the ruled pool's candidate block in the
    ruled unit, which holds the counts, the verdict and the profile a plan draws from. The verdict is read off that
    block, never recomputed, so the two cannot disagree."""
    chosen = floor_units["candidates"][RULED_POOL]
    return {"pool": RULED_POOL, "unit": RULED_UNIT, "ruling": RULING,
            "verdict": chosen["verdict_by_unit"][RULED_UNIT]["verdict"],
            "reads": f"floor_units.candidates.{RULED_POOL}"}


def floor_units_block(*, grid: SlotGrid, fig13: Profile | None, reads: Mapping[str, Sequence[VoiceBarRead]],
                      pieces: Mapping[str, Sequence[nc.NVoicePiece]], inside: bool | None) -> dict[str, object]:
    return {"note": FLOOR_UNITS_NOTE, "units": list(FLOOR_UNITS), "floor_bars": PROFILE_FLOOR_BARS,
            "registered_unit": UNIT_BARS, "registered_pool": list(CANDIDATE_POOLS["fig13_plus_fig4_solo_clean"]),
            "candidates": {label: candidate_block(grid=grid, pool_names=names, fig13=fig13, reads=reads,
                                                  pieces=pieces, inside=inside, drawn=label == RULED_POOL)
                           for label, names in CANDIDATE_POOLS.items()}}


def metre_verdicts(grids: Sequence[SlotGrid], palette: set[str], reads: Mapping[str, Sequence[VoiceBarRead]],
                   pieces: Mapping[str, Sequence[nc.NVoicePiece]], refs: Mapping[str, Reference]) -> dict[str, object]:
    out: dict[str, object] = {}
    for grid in grids:
        p3, p4, t4 = (profile(reads[name], grid, CLASS_SECONDARY) for name in (FIG13, "fig4_solo_clean", "trusted4"))
        pool = profile([*reads[FIG13], *reads["fig4_solo_clean"]], grid, CLASS_SECONDARY)
        ref = refs.get(grid.metre)
        n3, n4, nt = (p.bars if p else 0 for p in (p3, p4, t4))
        comparison = compare(p3, ref) if p3 is not None and ref is not None else None
        inside = None if comparison is None else not comparison.outside_2v_wilson
        name, reason = verdict(n3=n3, n_pool=n3 + n4, inside=inside, floor=PROFILE_FLOOR_BARS, unit=UNIT_BARS)
        name, reason = (VERDICT_NEITHER, f"no 2-voice peer profile for {grid.metre}; {reason}") if ref is None else (name, reason)
        floor = floor_units_block(grid=grid, fig13=p3, reads=reads, pieces=pieces, inside=inside)
        out[grid.metre] = {
            "in_prelude_palette": grid.metre in palette, "floor_bars": PROFILE_FLOOR_BARS,
            "secondary_c_bars": {"fig13": n3, "fig4_solo_clean": n4, "pooled": n3 + n4},
            "fig13_vs_2v_peer": comparison_record(comparison),
            "pooled_vs_2v_peer": comparison_record(compare(pool, ref) if pool is not None and ref is not None else None),
            "verdict": name, "reason": reason,
            "floor_units": floor,
            "beside_the_verdict": {
                "note": "added after the first run from R10(b)'s own wording ('a pooled 3v+4v TRUSTED keyboard population "
                        "that clears the 100-bar floor and agrees with the figural subset'); same Z x combined-SE rule "
                        "as the 2-voice comparison; changes no verdict",
                "trusted4_secondary_c_bars": nt, "fig13_plus_trusted4": n3 + nt,
                "weak_slots_disagreeing_fig13_vs_fig4_solo_clean": agreement(p3, p4),
                "weak_slots_disagreeing_fig13_vs_trusted4": agreement(p3, t4)},
            **({"ruled": ruled_block(floor)} if grid.metre in RULED_METRES else {})}
    return out


def reference_stamp(path: Path) -> object:
    """The 2-voice reference's own corpus stamp (its generation, not this run's), already validated by its loader."""
    meta = yaml.safe_load(path.read_text(encoding="utf-8"))["meta"]
    return meta["corpus"]


def _palette_verdicts(record: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    return {m: v for m, v in record["verdicts"].items() if v["in_prelude_palette"]}


def _pooled_p50(record: Mapping[str, Any], population: str) -> float | None:
    row = record["populations"][population]["density_attacks_per_whole_note_pooled_c"]["q10_50_90"]
    return None if row is None else row[P50_AT]


def _cell_p50(record: Mapping[str, Any], population: str, cell: str) -> float | None:
    row = record["populations"][population]["density_attacks_per_whole_note"].get(cell)
    return None if row is None or row["q10_50_90"] is None else row["q10_50_90"][P50_AT]


def _outcome(holds: bool) -> str:
    return OUTCOME_HOLDS if holds else OUTCOME_REFUTED


def preregistered_outcomes(record: Mapping[str, Any]) -> dict[str, object]:
    """F1-F6 STAMPED: every pre-registered expectation read back off the record this run just built, never
    re-worded and never re-read in a unit chosen after the run. F1 and F2 were registered in `secondary_c_bars`
    and are judged there; the movement-bar reading of each is reported beside its outcome, not instead of it."""
    palette = _palette_verdicts(record)
    unit = PREREGISTERED_UNIT["F1"]
    below = {m: v["floor_units"]["candidates"][FIG13]["counts"][unit] for m, v in palette.items()}
    f1_above = sorted(m for m, n in below.items() if n >= PROFILE_FLOOR_BARS)
    moved = {m: v["floor_units"]["candidates"][FIG13]["counts"][UNIT_MOVEMENT_BARS] for m, v in palette.items()}
    pooled = {m: v["floor_units"]["candidates"]["fig13_plus_fig4_solo_clean"]["counts"][unit]
              for m, v in palette.items()}
    f2_clear = sorted(m for m, n in pooled.items() if n >= PROFILE_FLOOR_BARS)
    f3_bars = {m: record["verdicts"][m]["floor_units"]["candidates"][FIG13]["counts"][UNIT_MOVEMENT_BARS]
               for m in F3_EMPTY_METRES}
    f4 = _pooled_p50(record, PREL2FIG)
    f5 = {rank: _cell_p50(record, FIG13, density_cell(RANK_TOP, rank, nc.ROLE_COMPANION))
          for rank in DENSITY_P50_FIG13_TOP_RUNNER}
    control = record["populations"][PREL2FIG].get(F6_CONTROL_METRE)
    f6 = None if control is None else control["vs_2v_peer"][CLASS_PRINCIPAL]
    return {
        "note": "every outcome below is read back off this record; a pre-registered expectation is reported, "
                "never tuned (way_of_working.md), and a negative result is written into the data.",
        "F1": {"statement": PREREGISTERED["F1"], "unit": unit,
               "outcome": _outcome(not f1_above),
               "evidence": {"fig13_by_palette_metre": below, "palette_metres_at_or_above_floor": f1_above,
                            "beside_in_movement_bars": moved,
                            "movement_bar_metres_at_or_above_floor":
                                sorted(m for m, n in moved.items() if n >= PROFILE_FLOOR_BARS)}},
        "F2": {"statement": PREREGISTERED["F2"], "unit": unit,
               "outcome": _outcome(f2_clear == [F2_PREDICTED_METRE]),
               "evidence": {"pooled_by_palette_metre": pooled, "palette_metres_clearing_floor": f2_clear,
                            "predicted_metre": F2_PREDICTED_METRE,
                            "why": f"the count clears the floor in {len(f2_clear)} palette metre(s) {f2_clear}, "
                                   f"not in {F2_PREDICTED_METRE} alone"}},
        "F3": {"statement": PREREGISTERED["F3"], "outcome": _outcome(not any(f3_bars.values())),
               "evidence": {"fig13_movement_bars": f3_bars}},
        "F4": {"statement": PREREGISTERED["F4"], "band": list(DENSITY_BAND_PREL2FIG_C_P50),
               "outcome": _outcome(f4 is not None and DENSITY_BAND_PREL2FIG_C_P50[0] <= f4
                                   <= DENSITY_BAND_PREL2FIG_C_P50[1]),
               "evidence": {"prel2fig_pooled_c_density_p50": f4,
                            "by_cell": {k: _cell_p50(record, PREL2FIG, k)
                                        for k in record["populations"][PREL2FIG]["density_attacks_per_whole_note"]}}},
        "F5": {"statement": PREREGISTERED["F5"], "expected": dict(DENSITY_P50_FIG13_TOP_RUNNER),
               "outcome": _outcome(f5 == dict(DENSITY_P50_FIG13_TOP_RUNNER)),
               "evidence": {"observed_p50": f5}},
        "F6": {"statement": PREREGISTERED["F6"], "metre": F6_CONTROL_METRE,
               "outcome": _outcome(f6 is not None and not f6["inside_2v_on_every_weak_slot"]),
               "evidence": {"prel2fig_principal_vs_2v": f6}},
    }


def unit_disagreements(record: Mapping[str, Any]) -> list[str]:
    """Every palette metre and candidate population where two floor UNITS give different verdicts. This is the
    S0 defect written into the data: the registered unit and R10's evidence unit do not agree, and R10 rules."""
    out: list[str] = []
    for metre, row in sorted(_palette_verdicts(record).items()):
        for label, candidate in sorted(row["floor_units"]["candidates"].items()):
            names = {unit: candidate["verdict_by_unit"][unit]["verdict"] for unit in FLOOR_UNITS}
            if len(set(names.values())) > 1:
                out.append(f"{metre} {label}: the floor unit moves the verdict -- "
                           + ", ".join(f"{u} {candidate['counts'][u]} -> {names[u]}" for u in FLOOR_UNITS)
                           + f" (floor {PROFILE_FLOOR_BARS}); R10 chooses the unit, not this tool")
    return out


def negative_results(record: Mapping[str, Any]) -> list[str]:
    """Palette metres without an admissible profile, the N=2 control's literal-test outcome, the unit
    disagreements and every refuted pre-registered expectation -- all stated in the data."""
    verdicts = record["verdicts"]
    out = [f"{m}: no admissible secondary weak-slot profile ({v['reason']})"
           for m, v in verdicts.items() if v["in_prelude_palette"] and v["verdict"] == VERDICT_NEITHER]
    out += unit_disagreements(record)
    out += [f"{key} REFUTED: {row['statement']}" for key, row in sorted(record["preregistered_outcomes"].items())
            if isinstance(row, dict) and row.get("outcome") == OUTCOME_REFUTED]
    control = record["populations"]["prel2fig"]
    for metre, block in control.items():
        cmp = block["vs_2v_peer"][CLASS_PRINCIPAL] if isinstance(block, dict) and "vs_2v_peer" in block else None
        if cmp is not None and not cmp["inside_2v_on_every_weak_slot"]:
            out.append(f"N=2 control prel2fig {metre}: the principal C profile fails the literal inside-the-2v-interval "
                       f"test at {len(cmp['outside_2v_wilson95'])}/{cmp['weak_slots']} weak slots, so the literal test "
                       f"separates this population's definition from peer_rhythm.yaml's, not N")
    return out


def main(argv: Sequence[str]) -> int:
    ap = argparse.ArgumentParser(description="Companion weak-slot profile: 3v/4v companions vs the 2-voice peer profile.")
    ap.add_argument("--db", required=True, help="canonical.db (main checkout: corpus\\canonical.db)")
    ap.add_argument("--topic", default=TOPIC)
    ns = ap.parse_args(argv)
    conn = nc.open_ro(ns.db)
    table = load_peer_rhythm_table(path=PEER_RHYTHM_TABLE_PATH, refusals=PEER_RHYTHM_REFUSALS_PATH)
    refs = {m: Reference(metre=m, bars=p.bars, rates=tuple(p.rates)) for m, p in table.profiles.items()}
    # The prelude's per-formation keys (KB3.4) at their two-voice row, so this tool's staged palette does not move.
    genre = project_formation_keys(
        merged=yaml.safe_load((GENRES_DIR / PRELUDE_GENRE_FILE).read_text(encoding="utf-8")), formation="keyboard_2",
        source=PRELUDE_GENRE_FILE)
    palette = {metre_text(n, d)
               for n, d in metre_palette(merged=genre, mode=PALETTE_MODE, final_surface=None, voice_count=3,
                                         authentic_frame=get_model(str(genre["form"])).final_frame_authentic())}
    pops = (nc.population("fig13"), nc.population("fig4_solo_clean"), nc.population("prel2fig"), nc.population("trusted4"))
    pieces = {pop.name: nc.load_population(conn, pop) for pop in pops}
    reads = {name: [r for p in ps for r in read_piece(p)] for name, ps in pieces.items()}
    named = {n for names in CANDIDATE_POOLS.values() for n in names} | {PREL2FIG}
    assert named <= set(pieces), f"main: the candidate pools name {sorted(named - set(pieces))}, which no run loads"
    metres = set().union(*(metres_of(ps) for ps in pieces.values())) | {tuple(int(x) for x in m.split("/")) for m in palette}
    grids = [slot_grid(n, d) for n, d in sorted(metres, key=lambda m: (m[0] / m[1], m))]  # lawcheck: L028 sort key only: bar length orders the report
    record = {
        "design": "docs/Tier3_Design/prelude_voices.md rev 4: sec 4.6 weak onsets, sec 4.2, R10, sec 10 S0",
        "reference": {"path": "data/mined/_corpus/peer_rhythm.yaml", "loader": "planner.peer_rhythm_table",
                      "profiled_metres": {m: r.bars for m, r in sorted(refs.items())},
                      "floor_unit": "extract_peer_rhythm counts ONE bar per two-voice bar (its rate's denominator "
                                    "is that bar count), so its 100-bar floor is a MOVEMENT-bar floor"},
        "prelude_palette_before_close_filter": sorted(palette), "floor_bars": PROFILE_FLOOR_BARS,
        "definitions": dict(DEFINITIONS), "verdict_rule": VERDICT_RULE, "preregistered": dict(PREREGISTERED),
        "caveats": [nc.CAVEAT_0471,
                    "trusted4 is a sensitivity count: R2 rules fig4_solo_clean the 4-voice TEXTURE population; trusted4 "
                    "is the register/harmony population and takes no part in the REGISTERED verdict -- it is one of "
                    "the candidate pooled populations R10 may name (`floor_units`)",
                    "movement bars for a 4-voice population are its assembled bars (nc.NVoicePiece.n_bars), the same "
                    "arithmetic that reproduces sec 3.5's fig13 counts; it is NOT the census `full bars` its "
                    "design_bars states, and no verdict is drawn from it here"],
        "verdicts": metre_verdicts(grids, palette, reads, pieces, refs),
        "populations": {name: population_block(rs, grids, refs) for name, rs in reads.items()}}
    record["preregistered_outcomes"] = preregistered_outcomes(record)
    record["negative_results"] = negative_results(record)
    out = nc.staged_dir(ns.topic)
    out.mkdir(parents=True, exist_ok=True)
    (out / OUTPUT_FILE).write_text(yaml.safe_dump(record, sort_keys=False, width=140), encoding="utf-8")
    nc.write_provenance(out, conn=conn, db_path=ns.db, tool="tools/research/mine_companion_profile.py",
                        populations={pop.name: pop.members for pop in pops},
                        extra={"reference_corpus": reference_stamp(PEER_RHYTHM_TABLE_PATH),
                               "restaged": list(RESTAGE_NOTES)})
    for metre, v in record["verdicts"].items():
        print(f"{metre:6} palette={v['in_prelude_palette']!s:5} {v['secondary_c_bars']} -> {v['verdict']}")
        for label, c in v["floor_units"]["candidates"].items():
            print(f"       {label:28} " + "  ".join(f"{u}={c['counts'][u]}->{c['verdict_by_unit'][u]['verdict']}"
                                                    for u in FLOOR_UNITS))
    for key, row in sorted(record["preregistered_outcomes"].items()):
        if isinstance(row, dict):
            print(f"{key}: {row['outcome']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
