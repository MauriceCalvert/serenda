# lawcheck: M008 a mining script: one read per statistic (analysis tool, operator ruling 2026-08-18)
"""J. S. Bach's episode BASS, mined for the FRAGEN idiom (design_fortspinnung.md S8.5.1 items 3-4, S8.5.2, S8.5.4).

Pure functions, one per idiom field, each returning plain dicts keyed by population (organ_trios, trio_sonatas,
sinfonias, wtc4); `tools/fortspinnung/episode_idiom_mine.py` assembles them into
`data/mined/nvoice/episode_idiom/episode_idiom.yaml`. Every number names its count.

READING (the design scratch's, ported: `output/fragen/design_scratch/bass_episodes.py` and its readers). Episodes are
`bach_episodes.json`'s (`tools/fortspinnung/bach_episodes.py`'s segmentation). A part is read as its LOWEST note per
attack (parts duplicated by `bach_episodes.lines_of` dropped). The episode BASS is the part with the lowest mean pitch
over the episode among the parts attacking at least 4 times in it (an episode with fewer than 2 such parts has none).
A SEAT is the bass's note ATTACKED on a strong point (`bach_episodes.strong_beats`: the half bar in duple metre, the
bar in triple). Harmony is tHarmony (onset, span, root_pc, quality), the row in force at a time.

- `seat_table`  W1: the seat's chord member by the ROOT MOTION into it (bass_more.py read 1, non-statement episodes).
- `seat_reach`  W2 REACH: the seat range of episodes of 6+ seats (seat_span.py, middle episodes).
- `figures`     W3: Bach's four-quaver half bars as diatonic offsets, keyed by root motion and seat interval
                (bass_table.py, pooled over the four populations; the ORDER only).
- `bass_borrows` W3 F6: whether the episode bass borrows source material beyond chance -- a thin call over the
                transform reader's BASS row (`episode_transforms.py`), which the assembler passes in.

  .venv\\Scripts\\python.exe tools\\fortspinnung\\episode_bass_mine.py   (prints the three DB-read fields as JSON)
"""
from __future__ import annotations

import bisect
import json
import sqlite3
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import cache
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bach_episodes as be  # noqa: E402
from bach_episodes_report import q  # noqa: E402
from episode_transforms import E_CLEAR  # noqa: E402

EPISODES = be.OUT / "bach_episodes.json"
POPULATIONS = ("organ_trios", "trio_sonatas", "sinfonias", "wtc4")
NON_STATEMENT = ("middle", "coda", "exposition")
WORKERS = 16                      # the machine's hardwired worker count (operator 2026-10-04)
LIMIT = 192                       # the scratch's Fraction denominator for json/tHarmony floats
MIN_ATTACKS = 4                   # a part attacking fewer times in an episode is not a bass candidate
REACH_SEATS = 6                   # seat_reach reads episodes of this many seats or more (3 bars of duple metre)
EIGHTH = Fraction(1, 8)
WINDOW = Fraction(1, 2)           # the figure window: four quavers (a half bar of 2/2 or 4/4, a bar of 2/4)
FIGURE_METRES = ((2, 2), (4, 4), (2, 4))
DIMINISHED = ("diminished", "halfdim7", "dim7")   # tHarmony qualities built on a diminished triad
MOTION = {0: "same", 1: "up step", 2: "up step", 3: "up 3rd", 4: "up 3rd", 5: "up 4th", 6: "tritone", 7: "down 4th",
          8: "down 3rd", 9: "down 3rd", 10: "down step", 11: "down step"}
MEMBERS = ("root", "third", "fifth", "seventh", "other")
_MOV = """SELECT m.ID, w.catalog, w.catalog_number, m.title, m.time_num, m.time_den, m.origin_tick, f.ppq, m.key,
       w.work_key, (SELECT COUNT(*) FROM tMovementMetre mm WHERE mm.movement = m.ID)
FROM tMovement m JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work WHERE m.ID = ?"""


@dataclass(frozen=True)
class Chord:
    onset: Fraction
    span: Fraction
    root: int
    quality: str


@dataclass(frozen=True)
class Movement:
    """One movement's reading: its parts' lowest-note lines, its tHarmony rows, its bach_episodes episodes."""
    pop: str
    movement: int
    num: int
    den: int
    lows: dict
    chords: tuple
    episodes: tuple          # (kind, lo, hi)

    @property
    def bar(self) -> Fraction:
        return Fraction(self.num, self.den)


# ---------------------------------------------------------------- reading

def _read(rec: dict) -> Movement:
    conn = sqlite3.connect(be.DB, uri=True)
    row = conn.execute(_MOV, (rec["movement"],)).fetchone()
    mid, _catalog, number, _title, num, den, origin, ppq, key, work_key, changes = row
    label = next((lab for lab in (key, work_key) if be._one_key(lab)), None) or rec.get("key_from_harmony")
    assert label is not None, f"movement {mid} (BWV {number}): no key label and no key_from_harmony in {EPISODES}"
    crow = be.CsMovementRow(label=f"BWV {number}", time_num=int(num), time_den=int(den), origin_tick=int(origin),
                            ppq=int(ppq), key_label=label, metre_changes=int(changes))
    parts = be.parts_of(crow, be._notes(conn, int(mid)))
    lows = {o: tuple(at[-1] for at in parts[o]) for o in be.lines_of(parts)}
    chords = tuple(Chord(Fraction(o).limit_denominator(LIMIT), Fraction(s).limit_denominator(LIMIT), int(r), str(qual))
                   for o, s, r, qual in conn.execute(
                       "select onset, span, root_pc, quality from tHarmony where movement=? order by onset", (mid,)))
    conn.close()
    eps = tuple((e["kind"], Fraction(e["lo"]).limit_denominator(LIMIT), Fraction(e["hi"]).limit_denominator(LIMIT))
                for e in rec["episodes"])
    return Movement(rec["pop"], int(mid), int(num), int(den), lows, chords, eps)


@cache
def movements() -> tuple[Movement, ...]:
    """Every measured movement of the four populations, read once on the 16 workers (in the json's order)."""
    assert EPISODES.exists(), f"{EPISODES} is missing: run tools\\fortspinnung\\bach_episodes.py first"
    recs = [r for r in json.loads(EPISODES.read_text(encoding="utf-8")) if r["pop"] in POPULATIONS and "episodes" in r]
    with Pool(WORKERS) as pool:
        return tuple(pool.map(_read, recs))


def chord_at(chords: tuple, t: Fraction) -> Chord | None:
    """The tHarmony row in force at t (the last starting at or before t), None past its span or before the first."""
    i = bisect.bisect_right([c.onset for c in chords], t) - 1
    if i < 0 or t >= chords[i].onset + chords[i].span:
        return None
    return chords[i]


def attacked(line: tuple, t: Fraction):
    return next((n for n in line if n.onset == t), None)


def member(pc: int, root: int) -> str:
    d = (pc - root) % 12   # lawcheck: L028 pitch-class fold
    if d == 0:
        return "root"
    if d in (3, 4):
        return "third"
    if d in (6, 7, 8):
        return "fifth"
    if d in (9, 10, 11):
        return "seventh"
    return "other"


def bass_part(mv: Movement, lo: Fraction, hi: Fraction) -> int | None:
    """The episode's bass: the lowest mean pitch over [lo, hi) among parts attacking MIN_ATTACKS times; None under 2."""
    means = {}
    for o, line in mv.lows.items():
        ins = be.inside(line, lo, hi)
        if len(ins) >= MIN_ATTACKS:
            means[o] = statistics.mean(n.midi for n in ins)
    return min(means, key=means.get) if len(means) >= 2 else None


def episodes(pop: str, kinds: tuple) -> list[tuple[Movement, Fraction, Fraction, tuple]]:
    """(movement, lo, hi, the bass line inside [lo, hi)) per episode of `kinds` with a bass."""
    out = []
    for mv in movements():
        if mv.pop != pop:
            continue
        for kind, lo, hi in mv.episodes:
            b = bass_part(mv, lo, hi) if kind in kinds else None
            if b is not None:
                out.append((mv, lo, hi, be.inside(mv.lows[b], lo, hi)))
    return out


# ---------------------------------------------------------------- W1 seat_table

def _motion_class(motion: str, chord: Chord, prev_seat: tuple | None) -> str:
    """The design's W1 class of a seat (S8.5.4): a diminished triad first, else by the root motion into it; a step
    split by the previous seat's member, a third by whether the new root repeats the previous seat's pitch class."""
    if chord.quality in DIMINISHED:
        return "diminished"
    if motion in ("up step", "down step"):
        return "step_after_root" if prev_seat is not None and prev_seat[1] == "root" else "step_after_other"
    if motion in ("up 3rd", "down 3rd"):
        return "third_root_repeats_seat" if prev_seat is not None and prev_seat[0] == chord.root else "third_root_new"
    if motion == "same":
        return f"same_after_{prev_seat[1] if prev_seat is not None and prev_seat[1] in ('root', 'third') else 'other'}"
    return {"up 4th": "fifth_fall", "down 4th": "fifth_rise", "tritone": "tritone"}[motion]


def _members(c: Counter) -> dict:
    n = sum(c.values())
    return {"n": n, "members": {m: c[m] for m in MEMBERS},
            "preferred": "root" if c["root"] >= c["third"] else "third",
            "root_share": round(c["root"] / n, 2) if n else None, "third_share": round(c["third"] / n, 2) if n else None}


def seat_table() -> dict:
    """W1 -- the seat's chord member by the ROOT MOTION into it, per population, over NON-STATEMENT episodes (middle,
    coda, exposition: bass_more.py's `all`; organ trios n = 1,008). A seat is counted when its strong point and the
    previous one both have a chord (a strong point without one resets the motion); the previous SEAT is the bass note
    attacked on the previous strong point.

    Returns {pop: {"n": int,
                   "by_motion": {motion: {"n", "members": {root, third, fifth, seventh, other: int},
                                          "preferred": "root" | "third", "root_share", "third_share"}},
                   "classes": {cls: <the same shape>}}}
    motion in MOTION's names (the folded root interval: same, up/down step, up/down 3rd, up 4th (the fifth fall),
    down 4th, tritone); cls the design's W1 classes: diminished (quality in DIMINISHED, any motion), fifth_fall,
    fifth_rise, step_after_root, step_after_other, third_root_new, third_root_repeats_seat, same_after_root,
    same_after_third, same_after_other, tritone. `preferred` is the commoner of root and third (W1 admits no fifth;
    a tie is root)."""
    out = {}
    for pop in POPULATIONS:
        by_motion: dict[str, Counter] = defaultdict(Counter)
        classes: dict[str, Counter] = defaultdict(Counter)
        for mv, lo, hi, bass in episodes(pop, NON_STATEMENT):
            prev_root, prev_seat = None, None
            for t in be.strong_beats(lo, hi, mv.bar, mv.num):
                ch = chord_at(mv.chords, t)
                n = attacked(bass, t)
                if ch is None:
                    prev_root, prev_seat = None, None
                    continue
                if n is not None and prev_root is not None:
                    deg = member(n.midi % 12, ch.root)   # lawcheck: L028 pitch-class fold
                    motion = MOTION[(ch.root - prev_root) % 12]   # lawcheck: L028 pitch-class fold
                    by_motion[motion][deg] += 1
                    classes[_motion_class(motion, ch, prev_seat)][deg] += 1
                prev_root = ch.root
                prev_seat = (n.midi % 12, member(n.midi % 12, ch.root)) if n is not None else None   # lawcheck: L028
        out[pop] = {"n": sum(sum(c.values()) for c in by_motion.values()),
                    "by_motion": {m: _members(c) for m, c in sorted(by_motion.items(), key=lambda kv: -sum(kv[1].values()))},
                    "classes": {k: _members(c) for k, c in sorted(classes.items())}}
    return out


# ---------------------------------------------------------------- W2 seat_reach

def seat_reach() -> dict:
    """W2 REACH -- per population, the SEAT RANGE (highest minus lowest seat, semitones) of MIDDLE episodes holding
    REACH_SEATS (6) or more seats (seat_span.py; design S8.5.1 item 3: p10 16 / 15 / 7 / 9).

    Returns {pop: {"p10": int, "p50": int, "p90": int, "n": int (episodes), "min_seats": 6}}."""
    out = {}
    for pop in POPULATIONS:
        ranges = []
        for mv, lo, hi, bass in episodes(pop, ("middle",)):
            seats = [s for s in (attacked(bass, t) for t in be.strong_beats(lo, hi, mv.bar, mv.num)) if s is not None]
            if len(seats) >= REACH_SEATS:
                ranges.append(max(s.midi for s in seats) - min(s.midi for s in seats))
        assert ranges, f"{pop}: no middle episode of {REACH_SEATS}+ seats in {EPISODES}"
        out[pop] = {"p10": q(ranges, .1), "p50": q(ranges, .5), "p90": q(ranges, .9), "n": len(ranges),
                    "min_seats": REACH_SEATS}
    return out


# ---------------------------------------------------------------- W3 figures

def _windows(pop: str) -> list[tuple[str, int, tuple[int, int, int]]]:
    """(root motion, seat interval, offsets) per four-quaver window of `pop`'s non-statement bass (bass_table.py):
    windows on the half-bar grid of 2/2, 4/4 and 2/4 movements whose four quavers and the next window's first note
    are all attacked and whose two window starts both have a chord; diatonic offsets from the window's first note."""
    out = []
    for mv in movements():
        if mv.pop != pop or (mv.num, mv.den) not in FIGURE_METRES:
            continue
        for _kind, lo, hi in mv.episodes:
            b = bass_part(mv, lo, hi)
            if b is None:
                continue
            by_on = {n.onset: n for n in be.inside(mv.lows[b], lo, hi + WINDOW)}
            t = lo + ((-lo) % WINDOW)
            while t + WINDOW <= hi:
                ns = [by_on.get(t + k * EIGHTH) for k in range(4)]
                nxt = by_on.get(t + WINDOW)
                c0, c1 = chord_at(mv.chords, t), chord_at(mv.chords, t + WINDOW)
                if all(ns) and nxt is not None and c0 is not None and c1 is not None:
                    offsets = tuple(n.pos - ns[0].pos for n in ns[1:])
                    out.append((MOTION[(c1.root - c0.root) % 12], nxt.pos - ns[0].pos, offsets))   # lawcheck: L028
                t += WINDOW
    return out


def figures() -> dict:
    """W3 -- the connector ORDER: Bach's four-quaver half bars as diatonic offsets from the seat, keyed by the root
    motion into the next window and the seat interval (diatonic steps to the next window's first note), POOLED over
    the four populations (bass_table.py's windows; S8.5.4 W3 reads the order only, so no key is empty).

    Returns {"n": int (windows), "by_population": {pop: int},
             "keys": {"<motion>|<interval:+d>": {"motion": str, "interval": int, "n": int,
                                                  "order": [{"offsets": [o1, o2, o3], "n": int}, ...]}}}
    `order` runs by count, ties by the offsets (canonical, never a hash); keys run by count, ties by name."""
    per_pop = {pop: _windows(pop) for pop in POPULATIONS}
    table: dict[tuple[str, int], Counter] = defaultdict(Counter)
    for rows in per_pop.values():
        for motion, interval, offsets in rows:
            table[(motion, interval)][offsets] += 1
    keys = sorted(table, key=lambda k: (-sum(table[k].values()), k))
    return {"n": sum(len(r) for r in per_pop.values()), "by_population": {p: len(r) for p, r in per_pop.items()},
            "keys": {f"{m}|{i:+d}": {"motion": m, "interval": i, "n": sum(table[(m, i)].values()),
                                     "order": [{"offsets": list(o), "n": c}
                                               for o, c in sorted(table[(m, i)].items(), key=lambda kv: (-kv[1], kv[0]))]}
                     for m, i in keys}}


# ---------------------------------------------------------------- W3 F6 bass_borrows

def bass_borrows(bass_rows: dict) -> dict:
    """W3 F6 -- per population, whether the episode BASS borrows source material beyond chance. The measurement is
    the transform reader's (`tools/fortspinnung/episode_transforms.py`, the port of transforms_measure.py; never a
    second copy here, A007): its BASS row -- the part with the lowest mean pitch in the movement -- over MIDDLE
    episodes, strict interval matches, the share of the bass's notes inside a borrowed fragment of 5+ notes under
    ANY transform ('ANY borrowed'), for its own sources and for each null replicate.

    `bass_rows` = {pop: {"notes": int, "own": float, "shuffle": [float, ...], "foreign": [float, ...]}}, shares in
    [0, 1], one per null replicate (SHUFFLE: the movement's own sources with their intervals permuted; FOREIGN: other
    movements' sources, rhythm rescaled). The null is the larger replicate MEAN (the scratch's 'own/null'); the call
    is the scratch's chance-spread rule: E = own / null, and each SHUFFLE replicate scored as own against the mean of
    the other shuffles and the foreign mean gives a chance E; the bass BORROWS iff E is above every chance E AND at least
    the transform reader's "clearly off chance" E (`episode_transforms.E_CLEAR`: one meaning of beyond chance for
    the verbs and the bass alike -- the organ trios' bass, E 1.20 against a chance E of 1.20, is AT chance).

    Returns {pop: {"borrows": bool, "notes": int, "own": float, "null": float, "excess": float (own - null),
                   "e": float, "chance_e_max": float, "replicates": int}}."""
    out = {}
    for pop in POPULATIONS:
        assert pop in bass_rows, f"bass_borrows: no transform-reader bass row for {pop} (episode_transforms.py)"
        row = bass_rows[pop]
        shuffle, foreign = list(row["shuffle"]), list(row["foreign"])
        assert len(shuffle) >= 2 and foreign, f"bass_borrows {pop}: needs 2+ shuffle replicates and 1+ foreign, got {row}"
        assert all(0 <= x <= 1 for x in [row["own"], *shuffle, *foreign]), f"bass_borrows {pop}: shares not in [0, 1]"
        f_mean = statistics.mean(foreign)
        null = max(statistics.mean(shuffle), f_mean)
        assert null > 0, f"bass_borrows {pop}: a zero null cannot judge chance ({row})"
        chance = [s / max(statistics.mean(shuffle[:k] + shuffle[k + 1:]), f_mean, 1e-9) for k, s in enumerate(shuffle)]
        e = row["own"] / null
        out[pop] = {"borrows": e >= E_CLEAR and e > max(chance), "notes": int(row["notes"]), "own": round(row["own"], 3),
                    "null": round(null, 3), "excess": round(row["own"] - null, 3), "e": round(e, 2),
                    "chance_e_max": round(max(chance), 2), "replicates": len(shuffle) + len(foreign)}
    return out


def main(argv: list[str]) -> int:
    print(json.dumps({"seat_table": seat_table(), "seat_reach": seat_reach(), "figures": figures()}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
