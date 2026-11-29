# lawcheck: M008 analysis tool -- M3.0's four items over the movement reads: one flat function per statistic
"""metric_regions_items -- M3.0's items F1-F4 over `metric_regions_read.MovementRead`s (output/nvoice_parts/m3/design.md S2).

Context, never a target or a cost (his 2026-09-19 ruling). F3 is the one STOP: a reproduction.

REGIONS, one per class member, by precedence statement > seam > joint > run > rest, under a statement SERIES (`exact`:
the exact entries' windows; `all`: every entry window):
  statement  t1 and t2 inside one window [lo, hi) AND the pair includes that window's entering voice;
  seam       an entry start of the series inside (t1, t2];
  joint      a barline strictly inside a run inside (t1, t2] (a run's EXIT barline is no joint);
  run        t1 and t2 inside one run's span;
  rest       anything else.
Extents: statement, run and rest are per-movement unions after precedence, in bars; seam and joint are POINT regions,
so they report members per point.

F4 reads every run joint, whatever the statement precedence (it assigns members, not joints).
"""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import combinations
from typing import Iterable, Mapping, Sequence

from checker.piece_checker_faults import MetricMember
from common.constants_piece import PIECE_CONSONANT_SEMITONE_CLASSES, PIECE_PERFECT_SEMITONE_CLASSES
from common.domain import Note
from theory.grid_harmony import degree_of_pc, natural_scale_pcs

from metric_regions_read import MovementRead, Window

SERIES = ("exact", "all")
REGIONS = ("statement", "seam", "joint", "run", "rest")
SPAN_REGIONS = ("statement", "run", "rest")
OCTAVE_SEMITONES = 12
OCTAVE_STEPS = 7
RESTATEMENTS = ("exact", "exact-but-link", "none", "absent")
HEADS = ("perfect", "imperfect", "dissonant", "no_common_attack")


# --- F1 / F2: regions ---------------------------------------------------------------------------------------------
def windows_of(r: MovementRead, series: str) -> tuple[Window, ...]:
    assert series in SERIES, f"statement series {series!r}; the series are {SERIES}"
    return tuple(w for w in r.statements if series == "all" or w.exact)


def run_spans(r: MovementRead) -> list[tuple[Fraction, Fraction]]:
    return [((first - 1) * r.bar, (first - 1 + length) * r.bar) for first, length, _s in r.runs]


def statement_window(m: MetricMember, windows: Sequence[Window]) -> Window | None:
    """The window labelling *m*: both its points inside it and its pair holding the window's entering voice."""
    return next((w for w in windows if w.lo <= m.t1 and m.t2 < w.hi and w.voice in (m.va, m.vb)), None)


def region(m: MetricMember, r: MovementRead, windows: Sequence[Window]) -> str:
    if statement_window(m, windows) is not None:
        return "statement"
    if any(m.t1 < w.lo <= m.t2 for w in windows):
        return "seam"
    if any(m.t1 < j <= m.t2 for j in r.joints):
        return "joint"
    if any(lo <= m.t1 and m.t2 < hi for lo, hi in run_spans(r)):
        return "run"
    return "rest"


def union_length(spans: Iterable[tuple[Fraction, Fraction]]) -> Fraction:
    total, cur_lo, cur_hi = Fraction(0), None, None
    for lo, hi in sorted(spans):
        if cur_hi is None or lo > cur_hi:
            total += (cur_hi - cur_lo) if cur_hi is not None else 0
            cur_lo, cur_hi = lo, hi
            continue
        cur_hi = max(cur_hi, hi)
    return total + ((cur_hi - cur_lo) if cur_hi is not None else 0)


def extents(r: MovementRead, windows: Sequence[Window]) -> dict[str, Fraction]:
    """Bars per span region after precedence, and points per point region."""
    stated: list[tuple[Fraction, Fraction]] = [(w.lo, w.hi) for w in windows]
    statement: Fraction = union_length(stated) / r.bar
    run: Fraction = union_length(stated + run_spans(r)) / r.bar - statement
    return {"statement": statement, "run": run, "rest": r.n_bars - statement - run,
            "seam": Fraction(len({w.lo for w in windows})), "joint": Fraction(len(r.joints))}


def f1_movement(r: MovementRead) -> dict[str, object]:
    """Per series: the class and the kind by region, and each region's extent."""
    out: dict[str, object] = {}
    for series in SERIES:
        windows = windows_of(r, series)
        by: Counter = Counter((region(m, r, windows), m.reported) for m in r.members)
        out[series] = {name: {"class": by[(name, False)] + by[(name, True)], "kind": by[(name, False)],
                              "extent": float(extents(r, windows)[name])} for name in REGIONS}
    return out


def f1_table(rows: Sequence[Mapping[str, object]]) -> dict[str, object]:
    """Pooled F1 over movement rows: counts summed, rates per 100 bars (span regions) or per point."""
    table: dict[str, object] = {}
    for series in SERIES:
        per: dict[str, dict[str, float]] = {}
        for name in REGIONS:
            klass = sum(row[series][name]["class"] for row in rows)
            kind = sum(row[series][name]["kind"] for row in rows)
            extent = sum(row[series][name]["extent"] for row in rows)
            scale = 100 if name in SPAN_REGIONS else 1
            per[name] = {"class": klass, "kind": kind, "extent": round(extent, 4),
                         "unit": "bars" if name in SPAN_REGIONS else "points",
                         "class_rate": round(scale * klass / extent, 4) if extent else None,
                         "kind_rate": round(scale * kind / extent, 4) if extent else None}
        table[series] = per
    return table


def f2_movement(r: MovementRead) -> dict[str, dict[str, int]]:
    """Inside statements, per series: members between the entering voice and a voice whose countersubject row
    overlaps the window, against the rest; and the most members inside any one window."""
    out: dict[str, dict[str, int]] = {}
    for series in SERIES:
        windows = windows_of(r, series)
        inside = [(m, statement_window(m, windows)) for m in r.members]
        inside = [(m, w) for m, w in inside if w is not None]
        with_cs = sum(1 for m, w in inside if any(
            c.lo < w.hi and w.lo < c.hi and c.voice in (m.va, m.vb) and c.voice != w.voice
            for c in r.countersubjects))
        per_window: Counter = Counter((w.lo, w.hi, w.voice) for _m, w in inside)
        out[series] = {"inside": len(inside), "with_countersubject": with_cs, "rest": len(inside) - with_cs,
                       "most_in_one_window": max(per_window.values(), default=0)}
    return out


# --- F4: per Bach joint -------------------------------------------------------------------------------------------
def key_of_bar(r: MovementRead, bar: int) -> str:
    held = [key for lo, hi, key in r.areas if lo <= bar <= hi]
    assert len(held) == 1, f"{r.work}: bar {bar} lies in {len(held)} key areas; tKeyArea tiles a movement once"
    return held[0]


def diatonic(midi: int, key: str) -> int:
    """A pitch's diatonic position in *key*: 7 steps an octave, counted from the tonic (`degree_of_pc`'s reading,
    a raised natural sitting on its natural's step)."""
    pcs: tuple[int, ...] = natural_scale_pcs(key=key)
    degree: int = degree_of_pc(pc=midi % OCTAVE_SEMITONES, key=key)  # lawcheck: L028 a pitch class
    natural: int = midi if midi % OCTAVE_SEMITONES == pcs[degree - 1] else midi - 1  # lawcheck: L028 a pitch class
    above_tonic: int = (pcs[degree - 1] - pcs[0]) % OCTAVE_SEMITONES  # lawcheck: L028 a pitch-class interval
    octave, rem = divmod(natural - pcs[0] - above_tonic, OCTAVE_SEMITONES)
    assert rem == 0, f"diatonic: {midi} in {key} does not sit on its natural step"
    return octave * OCTAVE_STEPS + degree - 1


def bar_notes(notes: Sequence[Note], r: MovementRead, bar: int) -> list[Note]:
    lo, hi = (bar - 1) * r.bar, bar * r.bar
    return [n for n in notes if lo <= n.onset < hi]


def bar_shape(notes: Sequence[Note], r: MovementRead, bar: int, *, chromatic: bool):
    """(onset pattern in the bar, the interval succession, the link into the next bar's first note or None)."""
    here, after = bar_notes(notes, r, bar), bar_notes(notes, r, bar + 1)
    key: str = key_of_bar(r, bar)
    pos = (lambda n: n.pitch) if chromatic else (lambda n: diatonic(n.pitch, key))
    pattern = tuple(n.onset - (bar - 1) * r.bar for n in here)
    steps = tuple(pos(b) - pos(a) for a, b in zip(here, here[1:]))
    link = pos(after[0]) - pos(here[-1]) if after else None
    return pattern, steps, link


def restatement(notes: Sequence[Note], r: MovementRead, before: int, *, chromatic: bool) -> str:
    """Does the voice restate bar *before* in bar *before*+1? A whole-unit octave displacement is admitted: links
    compare modulo the octave (a displaced unit moves only its link)."""
    if not bar_notes(notes, r, before) or not bar_notes(notes, r, before + 1):
        return "absent"
    pa, sa, la = bar_shape(notes, r, before, chromatic=chromatic)
    pb, sb, lb = bar_shape(notes, r, before + 1, chromatic=chromatic)
    if pa != pb or sa != sb:
        return "none"
    unit = OCTAVE_SEMITONES if chromatic else OCTAVE_STEPS
    same_link = la is not None and lb is not None and (la - lb) % unit == 0  # lawcheck: L028 an octave class
    return "exact" if same_link else "exact-but-link"


def head_vertical(a: Sequence[Note], b: Sequence[Note], start: Fraction, end: Fraction) -> str:
    """The first common attack in [start, end): perfect, imperfect or dissonant by semitone class."""
    b_at: dict[Fraction, int] = {n.onset: n.pitch for n in b}
    common = sorted((n.onset, n.pitch) for n in a if start <= n.onset < end and n.onset in b_at)
    if not common:
        return "no_common_attack"
    onset, pitch = common[0]
    cls: int = (pitch - b_at[onset]) % OCTAVE_SEMITONES  # lawcheck: L028 a semitone class
    if cls in PIECE_PERFECT_SEMITONE_CLASSES:
        return "perfect"
    return "imperfect" if cls in PIECE_CONSONANT_SEMITONE_CLASSES else "dissonant"


def runner(r: MovementRead, bar: int) -> int | None:
    """The voice with the most onsets in the bar, or None on a tie at the top or an empty bar."""
    counts = sorted(((len(bar_notes(ns, r, bar)), v) for v, ns in r.by_voice.items()), reverse=True)
    if not counts or counts[0][0] == 0 or (len(counts) > 1 and counts[0][0] == counts[1][0]):
        return None
    return counts[0][1]


def f4_joint(r: MovementRead, joint: Fraction) -> dict[str, object]:
    after: int = int(joint / r.bar) + 1          # the 1-based bar the joint opens
    before: int = after - 1
    voices = sorted(r.by_voice)
    heads = {f"{va}-{vb}": head_vertical(r.by_voice[va], r.by_voice[vb], joint, joint + r.bar)
             for va, vb in combinations(voices, 2)}
    run_before, run_after = runner(r, before), runner(r, after)
    return {"work": r.work, "bar": after,
            "restatement": {str(v): restatement(r.by_voice[v], r, before, chromatic=False) for v in voices},
            "restatement_chromatic": {str(v): restatement(r.by_voice[v], r, before, chromatic=True) for v in voices},
            "heads": heads, "members": sum(1 for m in r.members if m.t1 < joint <= m.t2),
            "runner": None if run_before is None or run_after is None else run_before != run_after}


def share(hits: int, total: int) -> Fraction | None:
    return Fraction(hits, total) if total else None


def reading(value: Fraction | None, *, reads_at_least: Fraction, converse_at_most: Fraction) -> str:
    """The decision table's band (FM S2.1 F3's shape): a share at or above reads, at or below reads the converse."""
    if value is None:
        return "no data"
    if value >= reads_at_least:
        return "reads"
    return "converse" if value <= converse_at_most else "no reading"


def f4_table(joints: Sequence[Mapping[str, object]], *, reads_at_least: Fraction,
             converse_at_most: Fraction) -> dict[str, object]:
    restated = Counter(c for j in joints for c in j["restatement"].values())
    restated_chromatic = Counter(c for j in joints for c in j["restatement_chromatic"].values())
    heads = Counter(h for j in joints for h in j["heads"].values())
    runners = Counter(j["runner"] for j in joints)
    t1 = share(restated["exact-but-link"], restated["exact"] + restated["exact-but-link"])
    t2 = share(heads["perfect"], sum(heads[h] for h in HEADS[:3]))
    t3 = share(runners[True], runners[True] + runners[False])
    band = {"reads_at_least": reads_at_least, "converse_at_most": converse_at_most}

    def row(value: Fraction | None, n: int) -> dict[str, object]:
        return {"share": None if value is None else round(float(value), 4), "n": n,
                "reading": reading(value, **band)}

    return {"joints": len(joints),
            "restatement": {c: restated[c] for c in RESTATEMENTS},
            "restatement_chromatic": {c: restated_chromatic[c] for c in RESTATEMENTS},
            "heads": {h: heads[h] for h in HEADS},
            "members_on_joints": sum(j["members"] for j in joints),
            "runner": {"changes": runners[True], "stays": runners[False], "undecided": runners[None]},
            "T1_link": row(t1, restated["exact"] + restated["exact-but-link"]),
            "T2_head_perfect": row(t2, sum(heads[h] for h in HEADS[:3])),
            "T3_swap": row(t3, runners[True] + runners[False])}
