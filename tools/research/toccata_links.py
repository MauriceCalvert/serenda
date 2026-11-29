# lawcheck: M008 an analysis/reporting CLI -- one chain reader and one tally, printed and mined as one artefact;
# cutting it at a statement count would scatter the link classes away from the tally that counts them.

"""Inside-the-unit excursions in Bach's toccata sequences: how chains of restated units break, and how
(docs/Tier3_Design/toccata/toccata_implement.md S4c items 2, 6 and 9; his "bach also inserts little excursions to
break monotony").

With ``--out`` the pooled tally (the nine fugues' gaps plus the sequence sections) is written as the composer's rules,
`data/mined/manualiter_toccata/sequence_links.yaml` (`_mined`): read by `planner.link_rules` (R10: the composer reads
this, never a Bach piece).

Reuses toccata_filler (the Read of a movement: outer lines TOP/BOTTOM, idea spans, GGL `_ggl_line`) and
toccata_seq_study.SECTIONS. Read-only on canonical.db.

A UNIT is a window [s + kP, s + (k+1)P), P a GGL period (quarter, half bar, bar, two bars), s a GGL start in either
outer line (or the first strike at a bar/half-bar line). --mode joint (default): the unit is the two outer lines'
distinct strikes together (the two-line cell an episode sequences); --mode line: one outer line at a time.
A strike is keyed (onset in the window, rank from the top among strikes at that onset). A LINK compares unit k with
unit k-1:
  exact    the same keys, every strike moved by the same GENERIC interval (2nd = 1-2 st, 3rd 3-4, 4th 5, tritone
           either, 5th 7, ...): a diatonic transposition, chromatic inflection free;
  step     exact, but its generic step differs from the previous link's (iii);
  varied   the same keys, 1..40% of the strikes off the transposition (ii); positions by ONSET: start (first onset),
           last (last onset), penult (the onset before), middle;
  rhythm   >= 60% of keys shared, <= 40% of the shared strikes off (iv);
  exchange (joint) the top line is the previous unit's bottom transposed, or the bottom the top's (v);
  free / thin  nothing of the above (thin: fewer than 3 strikes).
A CHAIN needs one exact link; it runs while links are exact/step/varied/rhythm/exchange; at a free/thin unit it
RESUMES when unit k+g (g = 1, 2) restates unit k-1 (an excursion of g units), else it ENDS: into an idea (entry),
held (thin), free, or the range end.

    .venv\\Scripts\\python.exe tools\\research\\toccata_links.py [--chains] [--mode joint|line] [--db canonical.db] [--out ...]
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from analysis.io.canonical_grid import movement_grid
from analysis.io.corpus_provenance import stamp_of, to_json
from common.constants import PITCH_CLASS_NAMES_MIXED
from toccata_filler import _FUGUES, _FUGUE_SQL, Fugue, Read, _build, _ggl_line, _inside, _read
from toccata_fragments import _notes
from toccata_seq_study import SECTIONS
from toccata_t1_study import _DB

_G: dict[int, float] = {0: 0, 1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3.5, 7: 4, 8: 5, 9: 5, 10: 6, 11: 6}
_VAR_MAX: float = 0.4
_RHY_SHARE: float = 0.7
MODE = "joint"
OCTAVE_FREE = True
REPEATS = [0]

Strike = tuple[tuple[int, int], int]     # ((onset in window, rank), midi)


def generic(d: int) -> float:
    s = 1 if d >= 0 else -1
    a = abs(d)
    return s * (7 * (a // 12) + _G[a % 12])  # lawcheck: L028 semitones to a generic interval, one unit


def compat(a: float, b: float) -> bool:
    return a == b or abs(a - b) == 0.5


def pname(m: int) -> str:
    return f"{PITCH_CLASS_NAMES_MIXED[m % 12]}{m // 12 - 1}"  # lawcheck: L028 pitch name and octave of a MIDI number


@dataclass  # L022-exempt: a study tool's working record, built and tallied in place
class Cmp:
    kind: str
    step: float | None = None
    mism: tuple[str, ...] = ()      # positions of the off strikes
    detail: str = ""


def where(off: int, onsets: list[int]) -> str:
    i = onsets.index(off)
    n = len(onsets)
    if i == n - 1:
        return "last"
    if i == 0:
        return "start"
    if i == n - 2 and n >= 4:
        return "penult"
    return "middle"


def compare(a: list[Strike], b: list[Strike]) -> Cmp:
    if len(a) < 3 or len(b) < 3:
        return Cmp("thin")
    ra, rb = dict(a), dict(b)
    if list(ra) == list(rb):
        keys, kind = list(rb), "same"
    else:
        keys = [k for k in rb if k in ra]
        if len(keys) < _RHY_SHARE * max(len(ra), len(rb)) or len(keys) < 3:
            return Cmp("free")
        kind = "rhythm"
    g = [generic(rb[k] - ra[k]) for k in keys]
    cands = {x for v in g for x in ((v,) if v == int(v) else (v - 0.5, v + 0.5))}
    best = max(cands, key=lambda c: (sum(compat(v, c) for v in g), compat(g[0], c)))
    onsets = sorted({k[0] for k in rb})
    off = [k for k, v in zip(keys, g) if not compat(v, best) and not (OCTAVE_FREE and any(compat(v + 7 * o, best) for o in (-2, -1, 1, 2)))]
    if len(off) > _VAR_MAX * len(keys):
        return Cmp("free")
    mism = tuple(where(k[0], onsets) for k in off)
    det = ",".join(f"{w}:{pname(ra[k])}>{pname(rb[k])}" for w, k in zip(mism, off))
    if kind == "rhythm":
        miss = len(rb) - len(keys)
        return Cmp("rhythm", best, mism, det + f" [{miss} new / {len(ra) - len(keys)} lost strikes]")
    return Cmp("exact" if not off else "varied", best, mism, det)


@dataclass  # L022-exempt: a study tool's working record, built and tallied in place
class Link:
    pos: int
    kind: str
    step: float | None
    mism: tuple[str, ...]
    origin: int
    k: int
    gap: int = 0
    detail: str = ""


@dataclass  # L022-exempt: a study tool's working record, built and tallied in place
class Chain:
    line: str
    period: str
    P: int
    start: int
    end: int = 0
    links: list[Link] = field(default_factory=list)
    ending: str = ""
    after: str = ""
    units: dict[int, list[Strike]] = field(default_factory=dict)
    strikes: set = field(default_factory=set)

    @property
    def score(self) -> float:
        """Ticks covered by exact links first; the other links count a quarter (the phase choice must not favour
        a reading that puts the variation anywhere in particular)."""
        w = {"exact": 1, "step": 0.5, "varied": 0.25, "rhythm": 0.25, "exchange": 0.25, "resume": 0.25}
        return self.P * sum(w.get(l.kind, 0) for l in self.links)

    aligned: int = 1    # 0 when the window starts on the metre's own grid for its period


class Tiler:
    """Units of one movement: a line's strikes, or both outer lines' distinct strikes, in a window."""

    def __init__(self, r: Read):
        self.r = r
        self.ticks = {n: [e.tick for e in ln.entries] for n, ln in r.lines.items()}

    def raw(self, name: str, lo: int, hi: int) -> list[tuple[int, int]]:
        ln, tk = self.r.lines[name], self.ticks[name]
        return [(e.tick, e.pitch) for e in ln.entries[bisect_left(tk, lo):bisect_left(tk, hi)]]

    def unit(self, name: str, lo: int, hi: int) -> list[Strike]:
        if name == "BOTH":
            s = sorted(set(self.raw("TOP", lo, hi)) | set(self.raw("BOTTOM", lo, hi)), key=lambda x: (x[0], -x[1]))
        else:
            s = self.raw(name, lo, hi)
        out: list[Strike] = []
        rank: dict[int, int] = {}
        for t, m in s:
            rank[t] = rank.get(t, -1) + 1
            out.append(((t - lo, rank[t]), m))
        return out


def build(r: Read, tl: Tiler, name: str, s: int, P: int, pn: str, hi_tick: int, ideas: bool) -> Chain | None:
    U = lambda k: tl.unit(name, s + k * P, s + (k + 1) * P)
    org = lambda k: s + k * P
    ch = Chain(name, pn, P, s)
    ch.units[0] = U(0)
    k, prev_step, pos = 1, None, 0
    while True:
        if org(k) + P > hi_tick:
            ch.ending = "range end"
            break
        ub = U(k)
        ua = ch.units[k - 1]
        c = compare(ua, ub)
        if c.kind in ("exact", "varied", "rhythm"):
            kind = c.kind
            if kind == "exact" and prev_step is not None and not compat(c.step, prev_step):
                kind = "step"
            pos += 1
            ch.links.append(Link(pos, kind, c.step, c.mism, org(k), k, detail=c.detail))
            ch.units[k] = ub
            prev_step = c.step
            k += 1
            continue
        if name == "BOTH":
            t0, b0 = tl.unit("TOP", org(k - 1), org(k)), tl.unit("BOTTOM", org(k - 1), org(k))
            t1, b1 = tl.unit("TOP", org(k), org(k + 1)), tl.unit("BOTTOM", org(k), org(k + 1))
            x1, x2 = compare(b0, t1), compare(t0, b1)
            if t0 != b0 and x1.kind in ("exact", "varied") and x2.kind in ("exact", "varied"):
                pos += 1
                ch.links.append(Link(pos, "exchange", None, (), org(k), k,
                                     detail=f"bottom>top {x1.kind}, top>bottom {x2.kind}"))
                ch.units[k] = ub
                prev_step = None
                k += 1
                continue
        resumed = False
        for g in (1, 2):
            if org(k + g) + P > hi_tick:
                break
            y = compare(ua, U(k + g))
            if y.kind in ("exact", "varied"):
                pos += 1
                ch.links.append(Link(pos, "resume", y.step, y.mism, org(k + g), k + g, gap=g,
                                     detail=f"{g} free unit(s) [{c.kind}], then {y.kind} on the pre-break unit, "
                                            f"step {y.step} over {g + 1} slots (chain step {prev_step})"))
                for q in range(0, g + 1):
                    ch.units[k + q] = U(k + q)
                prev_step = None
                k += g + 1
                resumed = True
                break
        if resumed:
            continue
        win = [t for (t, _), _m in ub]
        if ideas and any(_inside(r.idea_spans, org(k) + t) for t in win + [0]):
            ch.ending = "entry"
        elif c.kind == "thin":
            ch.ending = "held"
        else:
            ch.ending = "free"
        if org(k + 1) + P <= hi_tick and compare(ub, U(k + 1)).kind in ("exact", "varied", "rhythm"):
            ch.after = "+new"
        break
    if not ch.links or ch.links[0].kind not in ("exact", "varied") or not any(l.kind in ("exact", "step") for l in ch.links):
        return None
    ch.end = org(k)
    for i, u in ch.units.items():
        if i <= k - 1:
            ch.strikes.update((org(i) + t, m) for (t, _), m in u)
    return ch


def chains_for(r: Read, lo_tick: int, hi_tick: int, ideas: bool, gap_only: bool) -> list[Chain]:
    tl = Tiler(r)
    periods = {"quarter": r.ppq, "half bar": r.bar_ticks // 2, "bar": r.bar_ticks, "two bars": 2 * r.bar_ticks}
    names = ("BOTH",) if MODE == "joint" else ("TOP", "BOTTOM")
    cands: list[Chain] = []
    for name in names:
        for pn, P in periods.items():
            # window origins: every eighth of the metre's grid, plus GGL's own starts (strikes)
            starts: set[int] = set(range(r.grid.origin_tick, hi_tick, r.ppq // 2))
            for ln_name in (("TOP", "BOTTOM") if name == "BOTH" else (name,)):
                starts |= set(_ggl_line(r, r.lines[ln_name], P))
            grid_unit = r.ppq if pn == "quarter" else r.bar_ticks // 2 if pn == "half bar" else r.bar_ticks
            for s in sorted(starts):
                if s < lo_tick or s >= hi_tick:
                    continue
                if gap_only and _inside(r.idea_spans, s):
                    continue
                ch = build(r, tl, name, s, P, pn, hi_tick, ideas)
                if ch is None:
                    continue
                ch.aligned = 0 if (s - r.grid.origin_tick) % grid_unit == 0 else 1
                cands.append(ch)
    cands.sort(key=lambda c: (-c.score, c.aligned, c.P, c.start))
    chosen: list[Chain] = []
    for c in cands:
        span = c.end - c.start
        ov = sum(max(0, min(c.end, d.end) - max(c.start, d.start)) for d in chosen if d.line == c.line)
        if ov > 0.25 * span:  # lawcheck: L028 an overlap share of ticks, one unit
            continue
        if any(d.line != c.line and len(c.strikes & d.strikes) > 0.8 * max(1, len(c.strikes)) for d in chosen):
            continue
        chosen.append(c)
    seq = [c for c in chosen if any(l.step not in (None, 0) for l in c.links if l.kind in ("exact", "step"))]
    REPEATS[0] += len(chosen) - len(seq)
    return sorted(seq, key=lambda c: (c.start, c.line))


def bb(r: Read, t: int) -> str:
    b, beat = r.grid.bar_beat(onset_tick=t)
    return f"{b}.{float(beat):g}"


def code(l: Link) -> str:
    if l.kind == "varied":
        return "V(" + "/".join(sorted(set(l.mism))) + ")"
    if l.kind == "rhythm":
        return "R"
    return {"exact": "E", "step": "S", "exchange": "X", "resume": f"F{l.gap}"}[l.kind]


@dataclass  # L022-exempt: a study tool's working record, built and tallied in place
class Tally:
    chains: int = 0
    links: Counter = field(default_factory=Counter)
    runs: Counter = field(default_factory=Counter)
    breaks: Counter = field(default_factory=Counter)
    endings: Counter = field(default_factory=Counter)
    bypos: dict = field(default_factory=lambda: defaultdict(Counter))
    varpos: Counter = field(default_factory=Counter)
    varcount: Counter = field(default_factory=Counter)
    after_var: Counter = field(default_factory=Counter)
    after_step: Counter = field(default_factory=Counter)
    resumes: Counter = field(default_factory=Counter)
    resume_step: Counter = field(default_factory=Counter)
    join_only: int = 0
    last_only: int = 0
    run_then_var: Counter = field(default_factory=Counter)
    loose_len: Counter = field(default_factory=Counter)
    periods: Counter = field(default_factory=Counter)

    def add(self, o: "Tally") -> None:
        for k, v in vars(o).items():
            if isinstance(v, Counter):
                getattr(self, k).update(v)
            elif isinstance(v, defaultdict):
                for p, c in v.items():
                    self.bypos[p].update(c)
            else:
                setattr(self, k, getattr(self, k) + v)


def tally(chs: list[Chain]) -> Tally:
    t = Tally()
    for c in chs:
        t.chains += 1
        t.periods[c.period] += 1
        t.loose_len[min(len(c.links), 8)] += 1
        t.endings[c.ending + c.after] += 1
        run = 0
        for i, l in enumerate(c.links):
            nxt = c.links[i + 1] if i + 1 < len(c.links) else None
            t.links[l.kind] += 1
            t.bypos[min(l.pos, 4)][l.kind] += 1
            if l.kind == "varied":
                t.varcount[min(len(l.mism), 3)] += 1
                ws = set(l.mism)
                for w in ws:
                    t.varpos[w] += 1
                if ws <= {"last", "penult"}:
                    t.join_only += 1
                if ws == {"last"}:
                    t.last_only += 1
                if nxt is not None and nxt.kind != "resume" and l.k + 1 in c.units and l.k - 1 in c.units:
                    back = compare(c.units[l.k - 1], c.units[l.k + 1])
                    if back.kind == "exact":
                        t.after_var["old model restored (k+1 exact on k-1)"] += 1
                    elif nxt.kind in ("exact", "step"):
                        t.after_var["varied form kept"] += 1
                    else:
                        t.after_var[f"next link {nxt.kind}"] += 1
                else:
                    t.after_var["chain ends or excursion next"] += 1
            if l.kind == "step":
                prev = c.links[i - 1].step if i else None
                if nxt is None:
                    t.after_step["chain ends"] += 1
                elif nxt.kind == "exact":
                    t.after_step["new step kept"] += 1
                elif nxt.step is not None and prev is not None and compat(nxt.step, prev):
                    t.after_step["old step back"] += 1
                else:
                    t.after_step[f"next {nxt.kind}"] += 1
            if l.kind == "resume":
                t.resumes[f"gap {l.gap}"] += 1
                prev = next((x.step for x in reversed(c.links[:i]) if x.step is not None), None)
                if prev is not None and l.step is not None:
                    if compat(l.step, prev * (l.gap + 1)) or l.step == prev * (l.gap + 1):
                        t.resume_step["on the chain's course (step x slots)"] += 1
                    elif compat(l.step, prev):
                        t.resume_step["one step on (excursion took no slot)"] += 1
                    elif l.step == 0:
                        t.resume_step["same pitch (repeat)"] += 1
                    else:
                        t.resume_step["other step"] += 1
            if l.kind == "exact":
                run += 1
            else:
                if run:
                    t.runs[min(run, 6)] += 1
                    t.breaks[l.kind] += 1
                    if l.kind == "varied":
                        t.run_then_var[min(run, 4)] += 1
                run = 1 if l.kind == "step" else 0
        if run:
            t.runs[min(run, 6)] += 1
            t.breaks["end:" + c.ending] += 1
    return t


def fmt(t: Tally) -> str:
    L = sum(t.links.values())
    v = t.links["varied"]
    out = [f"  chains {t.chains} (periods {dict(t.periods)}); links {L}: "
           + ", ".join(f"{k} {n}" for k, n in t.links.most_common()),
           f"  chain length in links (8=8+): {dict(sorted(t.loose_len.items()))}",
           f"  exact runs (consecutive exact links at one step; 6=6+): {dict(sorted(t.runs.items()))}",
           f"  what breaks an exact run: {dict(t.breaks.most_common())}",
           f"  chain endings: {dict(t.endings.most_common())}",
           f"  varied links: strikes off {dict(sorted(t.varcount.items()))} (3=3+); positions {dict(t.varpos)}; "
           f"join-only (last/penult) {t.join_only}/{v}, last-only {t.last_only}/{v}",
           f"  after a varied link: {dict(t.after_var)}",
           f"  after a step change: {dict(t.after_step)}",
           f"  exact run length before a varied link: {dict(sorted(t.run_then_var.items()))}",
           f"  excursions resumed: {dict(t.resumes)}; resumed step: {dict(t.resume_step)}"]
    for p in (1, 2, 3, 4):
        c = t.bypos.get(p, Counter())
        n = sum(c.values())
        if n:
            out.append(f"  link {p}{'+' if p == 4 else ' '}: n={n:3d} exact {c['exact']} ({100*c['exact']/n:.0f}%) "
                       f"step {c['step']} varied {c['varied']} ({100*c['varied']/n:.0f}%) rhythm {c['rhythm']} "
                       f"exch {c['exchange']} resume {c['resume']}")
    return "\n".join(out)


def show(r: Read, chs: list[Chain]) -> None:
    for c in chs:
        codes = " ".join(code(l) for l in c.links)
        steps = " ".join(f"{l.step:+g}" if l.step is not None else "." for l in c.links)
        print(f"    {c.line:6s} {c.period:8s} {bb(r, c.start)}-{bb(r, c.end)}: {codes} | steps {steps} | ends "
              f"{c.ending}{c.after}")
        for l in c.links:
            if l.detail:
                print(f"        @{bb(r, l.origin)} {l.kind}: {l.detail}")


def movement_read(db: sqlite3.Connection, bwv: str, ordinal: int) -> Read:
    row = db.execute(_FUGUE_SQL, (bwv, ordinal)).fetchone()
    mid, num, den, ppq = (int(x) for x in row)
    last = db.execute("select max(n.bar) from tNote n join tActuator a on a.ID = n.actuator where a.movement = ?",
                      (mid,)).fetchone()[0]
    f = Fugue(f"{bwv}/{ordinal}", bwv, ordinal, mid, int(last), ())
    return _build(f, movement_grid(db, mid), _notes(db, mid, ppq), ppq, (num, den), {}, [])


def bar_tick(r: Read, bar: int) -> int:
    ts = [e.tick for ln in r.lines.values() for e, b in zip(ln.entries, ln.bars) if b >= bar]
    return min(ts) if ts else r.end_tick + 1


def main() -> None:
    global MODE
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", type=Path, default=_DB)
    ap.add_argument("--chains", action="store_true")
    ap.add_argument("--mode", choices=("joint", "line"), default="joint")
    ap.add_argument("--octave-strict", action="store_true", help="an octave-displaced strike counts as changed")
    ap.add_argument("--out", type=Path, default=None, help="write the pooled rules (data/mined/manualiter_toccata/"
                    "sequence_links.yaml)")
    a = ap.parse_args()
    MODE = a.mode
    global OCTAVE_FREE
    OCTAVE_FREE = not a.octave_strict
    db = sqlite3.connect(f"file:{a.db.as_posix()}?mode=ro", uri=True)
    pooled_a, pooled_b = Tally(), Tally()
    returning: list[str] = []
    fugue_movs = {(f.bwv, f.ordinal) for f in _FUGUES}
    print(f"# mode {MODE}\n# (a) the nine toccata fugues, chains starting where no idea sounds (gaps); "
          f"910/2 b61-82 left to (b)")
    for f in _FUGUES:
        r = _read(db, f)
        chs = chains_for(r, 0, r.end_tick + 1, ideas=True, gap_only=True)
        if f.label == "910/2":
            lo61, hi82 = bar_tick(r, 61), bar_tick(r, 83)
            chs = [c for c in chs if not lo61 <= c.start < hi82]
        t = tally(chs)
        pooled_a.add(t)
        back = _returns(r, chs)
        returning += [f.label] if back else []
        print(f"\n## {f.label}")
        print(fmt(t))
        print(f"  whole sequences returning later: {'; '.join(back) or 'none'}")
        if a.chains:
            show(r, chs)
    print("\n## (a) pooled")
    print(fmt(pooled_a))
    print("\n# (b) toccata_seq_study SECTIONS (whole sections, no idea test)")
    cache: dict = {}
    for bwv, ordn, lo, hi, what in SECTIONS:
        key = (bwv, ordn)
        if key not in cache:
            cache[key] = movement_read(db, bwv, ordn)
        r = cache[key]
        chs = chains_for(r, bar_tick(r, lo), bar_tick(r, hi + 1), ideas=False, gap_only=False)
        t = tally(chs)
        inside_a = key in fugue_movs and (bwv, lo) != ("910", 61)
        if not inside_a:
            pooled_b.add(t)
        print(f"\n## {bwv}/{ordn} b{lo}-{hi}: {what}{'  [fugue movement: counted in (a)]' if inside_a else ''}")
        print(fmt(t))
        if a.chains:
            show(r, chs)
    print("\n## (b) pooled (sections outside the fugue movements, plus 910/2 b61-82)")
    print(fmt(pooled_b))
    allp = Tally()
    allp.add(pooled_a)
    allp.add(pooled_b)
    print("\n## (a)+(b) pooled")
    print(fmt(allp))
    print(f"repetition chains (every exact link at step 0) left out: {REPEATS[0]}")
    if a.out is not None:
        doc = {"corpus_stamp": to_json(stamp_of(db, str(a.db))), "schema": "toccata_sequence_links",
               "slice": "toccata_fugues", "tool": "tools/research/toccata_links.py", "mode": MODE,
               "source": "docs/Tier3_Design/toccata/toccata_implement.md S4c (the nine fugues' gaps and the sequence "
                         "sections, pooled)", **_mined(allp),
               "returns": [len(returning), len(_FUGUES)], "returning": returning,
               "return_gap_bars": _RETURN_GAP_BARS}
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(yaml.safe_dump(doc, sort_keys=False, width=110), encoding="utf-8")
        print(f"wrote {a.out}")


_POSITIONS: dict[int, str] = {2: "2", 3: "3", 4: "4+"}
_RETURN_GAP_BARS: int = 4       # a return starts at least this many bars after the chain it restates has ended


def _returns(r: Read, chs: list[Chain]) -> list[str]:
    """Each chain (two links or more) that RESTATES an earlier chain of its period whole -- its first two units against
    the earlier's first two, exact or varied -- starting at least `_RETURN_GAP_BARS` bars after the earlier ends: a
    whole sequence returning (toccata_fragments.md S6.3 rule 4)."""
    out: list[str] = []
    long = [c for c in chs if len(c.links) >= 2 and {0, 1} <= set(c.units)]
    for later in long:
        for earlier in (c for c in long if c.P == later.P and c.end + _RETURN_GAP_BARS * r.bar_ticks <= later.start):
            if all(compare(earlier.units[i], later.units[i]).kind in ("exact", "varied") for i in (0, 1)):
                out.append(f"b{bb(r, earlier.start)} returns at b{bb(r, later.start)} ({later.period})")
                break
    return out


def _mined(t: Tally) -> dict:
    """The pooled tally as the composer's rules: per link position (2, 3, 4+) its link kinds; a varied link's strikes
    off (3 = 3+) and how many are the join's alone (the last one or two); after a varied link, its form kept or the old
    model restored; what breaks a run of exact links ('resume' = an excursion of free units, then the model again)."""
    return {"by_link": {name: dict(sorted(t.bypos.get(p, Counter()).items())) for p, name in _POSITIONS.items()},
            "strikes_changed": dict(sorted(t.varcount.items())),
            "join_only": [t.join_only, t.links["varied"]],
            "after_varied": {"kept": t.after_var["varied form kept"],
                             "restored": t.after_var["old model restored (k+1 exact on k-1)"]},
            "breaks": dict(t.breaks.most_common()),
            "exact_runs": dict(sorted(t.runs.items())),
            "excursions": dict(sorted(t.resumes.items()))}


if __name__ == "__main__":
    main()
