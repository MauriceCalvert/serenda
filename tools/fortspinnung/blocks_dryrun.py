# lawcheck: M008 a measurement script: one function per read (analysis tool, operator ruling 2026-08-18)
"""The SEQUENCED-BLOCK dry run (design_fortspinnung.md S8.12.1): may an episode be a block of the certified complex,
copied by the plan's harmony?

Reads the pickles `blocks_capture.py` writes (the played weave's pair, scoring, plan, homes, stamps and woven notes).
Per planned episode, every candidate -- WINDOW (the half bar of all three lines from beat 1, 2 or 3) x ORDERING (the
lines over the sounding parts; four parts: one upper part rests) x LEVEL (0..6) x SEATS (per part, the two seat octaves
nearest its last pitch that keep every copy inside its compass) -- is placed by the weave's own placement, sounded
through the plan's alteration channel and judged by the weave's own block acceptance (the pair gate, cadence-scoped
kinds relaxed off a cadence, plus the fusion/collision veto), as the faults it adds to its context (the woven bar
before the episode, cut at the episode's start). FITTING: at every half-bar line of the lapped bars the foundation
sounds the planned root or third and every part a planned chord tone.

  .venv\\Scripts\\python.exe tools\\fortspinnung\\blocks_dryrun.py <capture dir> <out json> [--workers 16]
"""
from __future__ import annotations

import argparse
import json
import pickle
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, replace
from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product
from math import ceil
from pathlib import Path

from checker.pair_scope import PAIR_DEFAULT
from checker.piece_checker import check_piece
from common.constants_piece import PIECE_CADENCE_SILENT_OFF_KINDS
from common.domain import FormalPlan, Note
from common.domain_plan import EpisodeSpec
from common.episode_transposition import sequence_offset
from theory.grid_harmony import slot_at
from weave.weave_alteration import sounded
from weave.weave_complex import WeaveComplex
from weave.weave_gate import gate_faults, relaxed_kinds
from weave.weave_line import WeaveLine
from weave.weave_note import Placed, to_notes
from weave.weave_place import realize_line
from weave.weave_register import complex_from_scoring
from weave.weave_stamp import stamp_spans
from weave.weave_station_key import station_at_key
from weave.weave_veto import accent_octaves, octave_shadows, strong_strikes, veto_faults

HALF: Fraction = Fraction(1, 2)
BEAT: Fraction = Fraction(1, 4)
WINDOWS: tuple[Fraction, ...] = (Fraction(0), Fraction(1, 4), Fraction(1, 2))
LEVELS: tuple[int, ...] = tuple(range(7))
SEATS_PER_PART: int = 2
DIATONIC: int = 7
FOLD: int = 3
STEP_MAX: int = 2
MINOR_THIRD: int = 3
MAJOR_THIRD: int = 4
# Kinds that read the END of a surface (its last sonority): a candidate block is always the end of the surface the
# dry run checks, so these fire on every candidate as an artefact of the read, never on the episode.
PIECE_END_KINDS: frozenset[str] = frozenset({"final_sonority"})
# The extra read is the PIECE standard off a cadence: the kinds it silences there (operator ruling 2026-08-24, "no
# warning for what Bach does regularly") are not counted; an episode never holds an authentic cadence.
UNCOUNTED: frozenset[str] = PIECE_END_KINDS | PIECE_CADENCE_SILENT_OFF_KINDS


@dataclass(frozen=True)
class Job:
    pickle_path: str
    index: int


@lru_cache(maxsize=4)
def _load(path: str) -> dict:
    with open(path, "rb") as fh:
        return pickle.load(fh)


def _smallest(d: int) -> int:
    """A diatonic interval folded to [-3, 3]."""
    return (d + FOLD) % DIATONIC - FOLD  # lawcheck: L028 a diatonic interval folded mod 7 (degree identity)


def window_line(line: WeaveLine, lo: Fraction) -> WeaveLine:
    """The half bar [lo, lo + 1/2) of *line*, a note sounding into it starting at its edge."""
    hi: Fraction = lo + HALF
    degs, durs, pls = [], [], []
    on: Fraction = Fraction(0)
    for deg, dur, pl in zip(line.degrees, line.durations, line.pitch_levels):
        off = on + dur
        if off > lo and on < hi:
            degs.append(deg)
            durs.append(min(off, hi) - max(on, lo))
            pls.append(pl)
        on = off
    return WeaveLine(tuple(degs), tuple(durs), tuple(p - pls[0] for p in pls), f"{line.name}[w{lo}]")


def copy_plan(ep: EpisodeSpec, bar: Fraction) -> list[tuple[Fraction, int]]:
    """(onset, level offset) per half-bar copy of the lapped bars: bar u at `sequence_offset(step, u)` (or the
    planned root's own offset off a sequence), its second half `r_u` (the planned half-bar root interval) above."""
    hp: tuple[int, ...] = ep.harmonic_progression
    first_bar: Fraction = (ep.start_bar - 1) * bar
    start: Fraction = first_bar + ep.start_offset
    lap_end: Fraction = (ep.start_bar - 1 + ep.bars - 1) * bar
    t: Fraction = ceil(start / HALF) * HALF
    out: list[tuple[Fraction, int]] = []
    while t < lap_end:
        u: int = int((t - first_bar) // bar)
        o: int = sequence_offset(step=ep.sequence_step, unit=u) if ep.sequence_step else _smallest(hp[2 * u] - hp[0])
        second: bool = (t - first_bar) % bar != 0
        out.append((t, o + (_smallest(hp[2 * u + 1] - hp[2 * u]) if second else 0)))
        t += HALF
    return out


def sequence_agrees(ep: EpisodeSpec) -> bool:
    """True iff the plan's lapped bars' roots move by `sequence_offset` (mod 7) -- the plan IS the sequence."""
    hp = ep.harmonic_progression
    return all((hp[2 * u] - hp[0] - sequence_offset(step=ep.sequence_step, unit=u)) % DIATONIC == 0  # lawcheck: L028 degree identity mod 7
               for u in range(ep.bars - 1))


def place(cx: WeaveComplex, line: WeaveLine, part: int, seat: int, copies: list[tuple[Fraction, int]],
          level: int) -> list[Placed]:
    out: list[Placed] = []
    for k, (onset, off) in enumerate(copies):
        out += realize_line(line=line, key=cx.key, seat_octave=seat, level=level + off, voice=part, onset=onset,
                            role=f"{line.name}", prov=f"blk.c{k}", pace=cx.pace_for(part, line.name))
    return out


def seats(cx: WeaveComplex, line: WeaveLine, part: int, copies: list[tuple[Fraction, int]], level: int,
          prev: int) -> list[tuple[int, list[Placed]]]:
    """The SEATS_PER_PART seat octaves whose copies all lie in the part's compass, nearest *prev* first."""
    lo, hi = cx.compass[part]
    fits: list[tuple[int, int, list[Placed]]] = []
    for s in range(11):
        notes = place(cx, line, part, s, copies, level)
        if notes and all(lo <= n.pitch <= hi for n in notes):
            fits.append((abs(notes[0].pitch - prev), s, notes))
    return [(s, notes) for _d, s, notes in sorted(fits, key=lambda f: (f[0], f[1]))[:SEATS_PER_PART]]


def ordered(cx: WeaveComplex, by_part: dict[int, list[Placed]]) -> bool:
    """The parts' mean pitches keep the vertical order top to bottom (no part seated across another)."""
    means = [sum(n.pitch for n in by_part[p]) / len(by_part[p]) for p in cx.parts.order if p in by_part]
    return all(a > b for a, b in zip(means, means[1:]))


def every_kind(cx: WeaveComplex, notes: list[Note]) -> frozenset:
    """EVERY fault the piece checker reports (errors and warnings, any kind), keyed (kind, onset, voices) -- the
    extra read beside the registered gate (S8.12.2), which admits all but three kinds off a cadence."""
    notes = sorted(notes, key=lambda n: (n.onset, n.voice, n.pitch))
    return frozenset((f.kind, f.onset, tuple(f.voices)) for f in check_piece(
        notes=notes, metre=cx.metre, voice_ranges=cx.compass, pairs=PAIR_DEFAULT) if f.kind not in UNCOUNTED)


def faults(cx: WeaveComplex, notes: list[Note], cadences: tuple) -> frozenset:
    if not notes:
        return frozenset()
    notes = sorted(notes, key=lambda n: (n.onset, n.voice, n.pitch))
    gate = {(f.kind, f.onset, tuple(f.voices)) for f in gate_faults(
        notes=notes, metre=cx.metre, compass=cx.compass, relaxed=relaxed_kinds(), cadences=cadences)}
    return frozenset(gate | veto_families(cx, notes))


def veto_families(cx: WeaveComplex, notes: list[Note]) -> set[tuple]:
    """The veto's hits, each keyed by its FAMILY (strike, shadow, accent; the rest fusion, collision or reach)."""
    hits = veto_faults(notes=notes, metre=cx.metre, veto=cx.veto)
    if not hits:
        return set()
    pairs = [p for p in cx.veto.pairs if set(p) <= {n.voice for n in notes}]
    named = {"veto:strike": set(strong_strikes(notes=notes, metre=cx.metre, pairs=pairs)),
             "veto:shadow": set(octave_shadows(notes=notes, metre=cx.metre)),
             "veto:accent": set(accent_octaves(notes=notes, metre=cx.metre))}
    return {(next((k for k, s in named.items() if h in s), "veto:fusion_collision_reach"), repr(h)) for h in hits}


def context(notes: list[Note], start: Fraction, bar: Fraction) -> list[Note]:
    """The woven bar before the episode, every note cut at the episode's start."""
    out: list[Note] = []
    for n in notes:
        if n.onset >= start or n.onset + n.duration <= start - bar:
            continue
        out.append(n if n.onset + n.duration <= start else replace(n, duration=start - n.onset))
    return out


def sounding(notes: list[Note], voice: int, t: Fraction) -> int | None:
    return next((n.pitch for n in notes if n.voice == voice and n.onset <= t < n.onset + n.duration), None)


def fit(cx: WeaveComplex, plan: FormalPlan, notes: list[Note], copies: list[tuple[Fraction, int]],
        parts: tuple[int, ...]) -> tuple[bool, bool]:
    """(the foundation on the planned root or third at every half-bar line, every part on a planned chord tone)."""
    bass_ok, all_ok = True, True
    for t, _o in copies:
        slot = slot_at(plan.harmonic_grid, t)
        thirds = {pc for pc in slot.chord_pcs if (pc - slot.root_pc) % 12 in (MINOR_THIRD, MAJOR_THIRD)}  # lawcheck: L028 pitch-class interval above the root
        b = sounding(notes, cx.parts.foundation, t)
        bass_ok &= b is not None and b % 12 in {slot.root_pc} | thirds  # lawcheck: L028 pitch class of a sounding pitch
        all_ok &= all((p := sounding(notes, v, t)) is None or p % 12 in slot.chord_pcs for v in parts)  # lawcheck: L028 pitch class of a sounding pitch
    return bass_ok, all_ok


def bass_stats(notes: list[Note], voice: int, span: Fraction) -> tuple[float, float]:
    line = sorted((n for n in notes if n.voice == voice), key=lambda n: n.onset)
    ivs = [abs(b.pitch - a.pitch) for a, b in zip(line, line[1:])]
    return len(line) / float(span / BEAT), (sum(1 for i in ivs if 0 < i <= STEP_MAX) / len(ivs)) if ivs else 0.0


def orderings(cx: WeaveComplex) -> list[tuple[int, ...]]:
    """Each assignment of the three lines (S, CS1, CS2) to sounding parts, as the part carrying line 0, 1, 2. Four
    parts: one UPPER part rests (the foundation always sounds)."""
    parts = cx.parts.order
    if len(parts) == len(cx.lines):
        return list(permutations(parts))
    out: list[tuple[int, ...]] = []
    for rest in (p for p in parts if p != cx.parts.foundation):
        out += list(permutations([p for p in parts if p != rest]))
    return out


def run_episode(job: Job) -> dict:
    d = _load(job.pickle_path)
    plan: FormalPlan = d["plan"]
    ep: EpisodeSpec = plan.episodes[job.index]
    home: WeaveComplex = complex_from_scoring(pair=d["pair"], scoring=d["scoring"], homes=d["homes"])
    cx: WeaveComplex = station_at_key(cx=home, key=ep.from_key)
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    start: Fraction = (ep.start_bar - 1) * bar + ep.start_offset
    copies = copy_plan(ep, bar)
    rec: dict = {"piece": Path(job.pickle_path).stem, "bar": ep.start_bar, "bars": ep.bars, "step": ep.sequence_step,
                 "device": ep.device, "key": ep.from_key, "copies": len(copies),
                 "sequence_agrees": sequence_agrees(ep) if ep.sequence_step else None}
    if len(copies) < 2:
        return rec | {"skipped": "fewer than two half-bar copies"}
    ctx = context(d["notes"], start, bar)
    cad = stamp_spans(d["stamps"])
    known = faults(cx, ctx, cad)
    prev = {v: sounding(ctx, v, start - Fraction(1, 64)) or cx.centres[v] for v in cx.parts.order}
    return rec | enumerate_candidates(cx, plan, ep, copies, ctx, cad, known, every_kind(cx, ctx) if ctx else
                                      frozenset(), prev, len(copies) * HALF)


def enumerate_candidates(cx, plan, ep, copies, ctx, cad, known, known_all, prev, span) -> dict:
    total = lawful = lawful_alone = fitting = bass_fit = clean = 0
    kinds: Counter = Counter()
    fit_kinds: Counter = Counter()
    fit_counts: list[int] = []
    models: set = set()
    fit_models: set = set()
    stats: list[tuple[float, float]] = []
    for w, order in product(WINDOWS, orderings(cx)):
        lines = [window_line(ln, w) for ln in cx.lines]
        for level in LEVELS:
            options = [seats(cx, lines[i], part, copies, level, prev[part]) for i, part in enumerate(order)]
            for choice in product(*options):
                by_part = {part: notes for part, (_s, notes) in zip(order, choice)}
                if not ordered(cx, by_part):
                    continue
                total += 1
                block = to_notes(sounded(block=[n for ns in by_part.values() for n in ns], grid=plan.harmonic_grid),
                                 cx.key)
                added = faults(cx, ctx + block, cad) - known
                alone = faults(cx, block, cad)
                lawful_alone += not alone
                if added:
                    kinds.update({f[0] for f in added})
                    continue
                lawful += 1
                models.add((str(w), order))
                b_ok, a_ok = fit(cx, plan, block, copies, order)
                bass_fit += b_ok
                if b_ok and a_ok:
                    fitting += 1
                    fit_models.add((str(w), order))
                    stats.append(bass_stats(block, cx.parts.foundation, span))
                    extra = every_kind(cx, ctx + block) - known_all
                    fit_kinds.update({f[0] for f in extra})
                    fit_counts.append(len(extra))
                    clean += not extra
    return {"candidates": total, "lawful": lawful, "lawful_alone": lawful_alone, "bass_fit": bass_fit,
            "fitting": fitting, "models": sorted(f"{w}|{o}" for w, o in models),
            "fit_models": sorted(f"{w}|{o}" for w, o in fit_models), "refusals": dict(kinds),
            "fit_clean": clean, "fit_fault_kinds": dict(fit_kinds), "fit_fault_counts": sorted(fit_counts),
            "bass_attacks_per_beat": sorted(s[0] for s in stats), "bass_steps": sorted(s[1] for s in stats)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("capture", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--workers", type=int, default=16)
    a = ap.parse_args()
    jobs = [Job(str(p), i) for p in sorted(a.capture.glob("*.pkl")) for i in range(len(_load(str(p))["plan"].episodes))]
    t0 = time.time()
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        recs = list(pool.map(run_episode, jobs))
    a.out.write_text(json.dumps({"seconds": round(time.time() - t0, 1), "episodes": recs}, indent=1))
    print(f"{len(recs)} episodes in {time.time() - t0:.0f}s -> {a.out}")


if __name__ == "__main__":
    main()
