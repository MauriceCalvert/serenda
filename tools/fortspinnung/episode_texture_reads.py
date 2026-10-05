# lawcheck: M008 a measurement script: one read per statistic (analysis tool, operator ruling 2026-08-18)
"""Bach's MIDDLE episodes: the IMITATION, REST and RECALL reads the FRAGEN idiom needs (design_fortspinnung.md
S8.5.2, S8.5.7), ported from the design scratch (`output/fragen/design_scratch/rd_db_extra.py` R and M,
`rd_db_extra2.py` M, `rd_json_derived.py` rests and imitation) onto the committed segmentation.

SEGMENTATION is `bach_episodes.py`'s, unchanged: the same subject, entries, merged statement spans, episodes (gaps of
at least half a bar) and kinds (exposition / middle / coda). `imitations()` reads `bach_episodes.json` (its
IMITATION read); `rests()` and `recall()` re-read the parts' lines from canonical.db (read-only), one movement per
worker on 16 workers.

  .venv\\Scripts\\python.exe tools\\fortspinnung\\episode_texture_reads.py
writes output/fragen/s0_mine/episode_texture_reads.json (gitignored) and prints it.
"""
from __future__ import annotations

import functools
import json
import math
import sqlite3
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from multiprocessing import Pool
from pathlib import Path

from analysis.device.countersubject_types import CsMovementRow
from analysis.device.extract_subject_extent import beat_of
from analysis.device.extract_subject_openings import opening_of, parts_of
from analysis.device.extract_subject_openings_io import _notes, _one_key
from analysis.io.canonical_grid import movement_grid
from common.constants import DIATONIC_DEGREE_COUNT, HEAD_IMITATED

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bach_episodes as BE  # noqa: E402
from bach_episodes_report import q  # noqa: E402

REPO = HERE.parents[1]
EPISODES_JSON = REPO / "output" / "fortspinnung" / "bach_episodes.json"
OUT = REPO / "output" / "fragen" / "s0_mine" / "episode_texture_reads.json"
POPULATIONS = ("organ_trios", "trio_sonatas", "sinfonias", "wtc4")
# The scratch's control pool for the lap-unit recall (rd_db_extra2: a metre-matched movement of the same population,
# else of any of these, in this order) -- wtc3 stays in it so every control is the scratch's.
CONTROL_POOL = ("organ_trios", "trio_sonatas", "sinfonias", "wtc3", "wtc4")
WORKERS = 16
RECALL_WINDOW = 8          # notes in a recalled figure
RETURN_AT = 0.5            # an episode at least this share recalled is a RETURN
NEW_AT = 0.1               # an episode at most this share recalled is NEW
SHARE_DIGITS = 3
DELAY_DENOMINATOR = 48     # delays are beat fractions of a 1/64 grid read in beats
# Diatonic interval mod DIATONIC_DEGREE_COUNT -> its class (an interval and its inversion share one: a fifth below
# is in a fourth's class).
INTERVAL_CLASS = {0: "unison/octave", 1: "2nd/7th", 6: "2nd/7th", 2: "3rd/6th", 5: "3rd/6th", 3: "4th/5th",
                  4: "4th/5th"}
CLASS_ORDER = ("4th/5th", "unison/octave", "2nd/7th", "3rd/6th")


# ---------------------------------------------------------------- pure helpers

def interval_class(steps: int) -> str:
    """The class of a diatonic interval (signed steps): 'unison/octave', '2nd/7th', '3rd/6th' or '4th/5th'."""
    return INTERVAL_CLASS[steps % DIATONIC_DEGREE_COUNT]


def direction(steps: int) -> str:
    """Where the answer sits against the figure it restates: 'above', 'below' or 'same' (the same degree)."""
    return "above" if steps > 0 else "below" if steps < 0 else "same"


def recall_class(share: float) -> str:
    """An episode by the share of its notes recalled from earlier episodes: 'return' (at least RETURN_AT), 'new' (at
    most NEW_AT), else 'partial' -- Bach's recall is either-or (design S8.5.7)."""
    assert 0.0 <= share <= 1.0, f"a recalled share lies in [0, 1], got {share}"
    return "return" if share >= RETURN_AT else "new" if share <= NEW_AT else "partial"


def silent_beats_before(line: BE.Line, lo: Fraction, hi: Fraction, beat: Fraction) -> int:
    """Whole beats, counted back from the episode's end `hi`, in which the part sounds nothing at mid-beat."""
    run, t = 0, hi - beat
    while t >= lo and BE.sounding_at(line, t + beat / 2) is None:
        run += 1
        t -= beat
    return run


def ratio(k: int, n: int) -> dict:
    """A share with its count: {'k': k, 'n': n, 'share': k / n (None when n is 0)}."""
    return {"k": k, "n": n, "share": round(k / n, SHARE_DIGITS) if n else None}


def ranked(counts: Counter) -> list[dict]:
    """Counter keys (tuples of (field, value) pairs) as rows, most frequent first, ties in key order."""
    return [{**dict(key), "n": n} for key, n in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))]


# ---------------------------------------------------------------- 1. imitation (bach_episodes.json)

def _middle(rows: list[dict], pop: str) -> list[tuple[dict, dict]]:
    return [(m, e) for m in rows if m["pop"] == pop and "episodes" in m for e in m["episodes"] if e["kind"] == "middle"]


def _imitation_population(rows: list[dict], pop: str) -> dict:
    eps = _middle(rows, pop)
    triples: Counter = Counter()
    by_class: Counter = Counter()
    by_delay: Counter = Counter()
    by_delay_bars: Counter = Counter()
    by_direction: Counter = Counter()
    delays: list[float] = []
    for m, e in eps:
        num, den = (int(x) for x in m["metre"].split("/"))
        beat_in_bars = beat_of(num, den) / Fraction(num, den)
        for im in e["imitation"]:
            beats = Fraction(im["delay_beats"]).limit_denominator(DELAY_DENOMINATOR)
            cls, way = interval_class(im["interval"]), direction(im["interval"])
            triples[(("class", cls), ("delay_beats", str(beats)), ("direction", way))] += 1
            by_class[(("class", cls),)] += 1
            by_delay[(("delay_beats", str(beats)),)] += 1
            by_delay_bars[(("delay_bars", str(beats * beat_in_bars)),)] += 1
            by_direction[(("direction", way),)] += 1
            delays.append(im["delay_beats"])
    n = sum(by_class.values())
    with_imitation = sum(1 for _, e in eps if e["imitation"])
    return {
        "episodes": len(eps), "imitations": n,
        "ranked": ranked(triples), "by_class": ranked(by_class), "by_delay_beats": ranked(by_delay),
        "by_delay_bars": ranked(by_delay_bars), "by_direction": ranked(by_direction),
        "fact5": {"episodes_with_imitation": ratio(with_imitation, len(eps)),
                  "delay_beats_p10_p50_p90": [q(delays, p) for p in (0.1, 0.5, 0.9)],
                  "interval_class_share": {c: ratio(by_class[(("class", c),)], n) for c in CLASS_ORDER}},
    }


def imitations(source: Path = EPISODES_JSON) -> dict:
    """Per population, Bach's answers inside middle episodes (bach_episodes.py's IMITATION read: per ordered pair of
    parts, the EARLIEST restatement by the second of a non-scale 5-note window of the first, same rhythm, every
    semitone interval within one of the figure's, delay in (0, one bar]; at most one answer per ordered pair).

    Returns {pop: {
        'episodes': int (middle episodes), 'imitations': int (answers, the n of every ranking),
        'ranked': [{'class': str, 'delay_beats': str (a fraction), 'direction': 'above'|'below'|'same', 'n': int}, ...]
                  (class x delay x direction, most frequent first),
        'by_class' | 'by_delay_beats' | 'by_delay_bars' | 'by_direction': [{<field>: str, 'n': int}, ...] (marginals),
        'fact5': {'episodes_with_imitation': {'k', 'n', 'share'}, 'delay_beats_p10_p50_p90': [float, float, float],
                  'interval_class_share': {class: {'k', 'n', 'share'}}}}}.
    The direct form only: the read does not seek inverted answers."""
    assert source.exists(), f"{source} is missing: run tools/fortspinnung/bach_episodes.py first"
    rows = json.loads(source.read_text(encoding="utf-8"))
    return {pop: _imitation_population(rows, pop) for pop in POPULATIONS}


# ---------------------------------------------------------------- the corpus pass (rests and recall)

def segment(conn: sqlite3.Connection, row: tuple) -> dict | None:
    """`bach_episodes.measure`'s segmentation, keeping the parts' lines: {'bwv', 'lines', 'sources', 'bar', 'beat',
    'eps': [(lo, hi, kind, next entry's part or None)]}; None where measure skips the movement."""
    mid, _catalog, number, title, num, den, origin, ppq, key, work_key, changes = row
    label = next((lab for lab in (key, work_key) if _one_key(lab)), None)
    if label is None:
        first = conn.execute("select local_key from tHarmony where movement = ? order by onset limit 1", (mid,)).fetchone()
        label = first[0] if first and _one_key(first[0]) else None
    notes = _notes(conn, int(mid))
    if not notes or label is None or changes:
        return None
    crow = CsMovementRow(label=f"BWV {number} {title}", time_num=int(num), time_den=int(den),
                         origin_tick=int(origin), ppq=int(ppq), key_label=label, metre_changes=int(changes))
    opening = opening_of(crow, notes, bwv=str(number), title=title or "", metre=movement_grid(conn, int(mid)).metre)
    if isinstance(opening, str) or opening.selection != HEAD_IMITATED or opening.answer_onset is None:
        return None
    parts = parts_of(crow, notes)
    lines = BE.lines_of(parts)
    answer = BE.answer_onset_of(opening, parts, lines)
    subject = BE.subject_of(parts, opening, answer)
    if subject is None:
        return None
    bar, beat = Fraction(int(num), int(den)), beat_of(int(num), int(den))
    length = answer - subject[0].onset
    found = BE.entries(lines, subject)
    spans: list[list[Fraction]] = []
    for onset, _o in found:
        if spans and onset <= spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], onset + length)
        else:
            spans.append([onset, onset + length])
    end = max(n.end for ln in lines.values() for n in ln)
    first_in: dict[int, Fraction] = {}
    repeat_at = None
    for onset, o in found:
        if o in first_in and repeat_at is None:
            repeat_at = onset
        first_in.setdefault(o, onset)
    candidates = [t for t in (max(first_in.values()) if len(first_in) >= 2 else None, repeat_at) if t is not None]
    all_in = min(candidates) if candidates else None
    sources = {"head": subject[:math.ceil(len(subject) / 2)], "tail": subject[len(subject) // 2:],
               "cs": BE.countersubject_of(opening, lines, answer, length)}
    eps = []
    for lo, hi in [(a[1], b[0]) for a, b in zip(spans, spans[1:])] + [(spans[-1][1], end)]:
        if hi - lo < bar / 2:
            continue
        kind = "coda" if hi == end else ("exposition" if all_in is None or lo < all_in else "middle")
        nxt = [o for t, o in found if t == hi]
        eps.append((lo, hi, kind, nxt[0] if nxt else None))
    return {"bwv": number, "lines": lines, "sources": sources, "bar": bar, "beat": beat, "eps": eps}


def _units(bar: Fraction, beat: Fraction) -> list[Fraction]:
    return [bar, bar / 2, beat] if bar / 2 != beat else [bar, beat]


def _windows(line: BE.Line, lo: Fraction, hi: Fraction) -> list[tuple[int, tuple, tuple, bool]]:
    """Every RECALL_WINDOW-note window of the part inside [lo, hi): (index, attack gaps, diatonic steps, a plain
    equal-value one-way scale)."""
    notes = BE.inside(line, lo, hi)
    out = []
    for i in range(len(notes) - RECALL_WINDOW + 1):
        w = notes[i:i + RECALL_WINDOW]
        g = tuple(BE.gaps(w))
        st = tuple(b.pos - a.pos for a, b in zip(w, w[1:]))
        scale = len(set(g)) == 1 and all(abs(x) == 1 for x in st) and len({x > 0 for x in st}) == 1
        out.append((i, g, st, scale))
    return out


def _inverted(st: tuple) -> tuple:
    return tuple(-x for x in st)


def _lap_units(line: BE.Line, lo: Fraction, hi: Fraction, units: list[Fraction]) -> list[tuple]:
    out = []
    for r in BE.lap_runs(line, lo, hi, units):
        u = BE.unit_at(line, Fraction(r["at"]).limit_denominator(64), Fraction(r["unit"]).limit_denominator(64))
        if u:
            out.append((tuple(n.onset - u[0].onset for n in u), tuple(b.pos - a.pos for a, b in zip(u, u[1:]))))
    return out


def _source_keys(sources: dict) -> set:
    keys: set = set()
    for src in sources.values():
        for j in range(len(src) - BE.WIN + 1):
            w = src[j:j + BE.WIN]
            st = tuple(b.pos - a.pos for a, b in zip(w, w[1:]))
            keys.add((tuple(BE.gaps(w)), st))
            keys.add((tuple(BE.gaps(w)), _inverted(st)))
    return keys


def _figure_keys(seg: dict) -> set:
    """Every non-scale window of every episode (any kind) of a control movement, direct and inverted."""
    keys: set = set()
    for (lo, hi, _kind, _nxt) in seg["eps"]:
        for ln in seg["lines"].values():
            for (_i, g, st, scale) in _windows(ln, lo, hi):
                if not scale:
                    keys.add((g, st))
                    keys.add((g, _inverted(st)))
    return keys


def _unit_keys(seg: dict) -> set:
    units = _units(seg["bar"], seg["beat"])
    keys: set = set()
    for (lo, hi, _kind, _nxt) in seg["eps"]:
        for ln in seg["lines"].values():
            for u in _lap_units(ln, lo, hi, units):
                keys.add(u)
                keys.add((u[0], _inverted(u[1])))
    return keys


def _rest_reads(seg: dict, lo: Fraction, hi: Fraction, nxt: int | None, c: Counter) -> None:
    """R: per part, silence before the next entry (rd_db_extra) and its longest rest (rd_json_derived)."""
    lines, bar, beat = seg["lines"], seg["bar"], seg["beat"]
    longest = BE.thinning(lines, lo, hi, beat)["longest_rest_beats"]
    c["R_episodes"] += 1
    c["R_any_part_rests_2"] += any(b >= 2 for b in longest.values())
    if nxt is None:
        return
    c["R_with_next"] += 1
    for o, ln in lines.items():
        run = silent_beats_before(ln, lo, hi, beat)
        tag = "next" if o == nxt else "other"
        c[f"R_{tag}_parts"] += 1
        c[f"R_{tag}_rests_1"] += longest[o] >= 1
        c[f"R_{tag}_rests_2"] += longest[o] >= 2
        c[f"R_{tag}_last_beat"] += run >= 1
        c[f"R_{tag}_last_2_beats"] += run >= 2
        c[f"R_{tag}_last_bar"] += run * beat >= bar
        c[f"R_{tag}_start_silent"] += BE.sounding_at(ln, lo + beat / 2) is None


def _recall_reads(seg: dict, lo: Fraction, hi: Fraction, memory: dict, ctx: dict, c: Counter) -> float | None:
    """M: this middle episode's notes covered by figures heard in an earlier episode (rd_db_extra, rd_db_extra2);
    returns its recalled share (None when no part holds a whole figure)."""
    total, recalled = 0, 0
    cur_units: set = set()
    for o, ln in seg["lines"].items():
        keys = _windows(ln, lo, hi)
        if not keys:     # a part without a whole figure adds neither notes nor lap units (the scratch's reads)
            continue
        cur_units.update(_lap_units(ln, lo, hi, ctx["units"]))
        cov, same, other, cov_free, tot_free, cov_ctrl = set(), set(), set(), set(), set(), set()
        for (i, g, st, scale) in keys:
            span = range(i, i + RECALL_WINDOW)
            in_src = (g[:BE.WIN - 1], st[:BE.WIN - 1]) in ctx["source_keys"]
            if not in_src:
                tot_free.update(span)
            if scale:
                continue
            heard_in = memory.get((g, st), set())
            if heard_in:
                cov.update(span)
                same.update(span if o in heard_in else ())
                other.update(span if heard_in - {o} else ())
                cov_free.update(span if not in_src else ())
            cov_ctrl.update(span if (g, st) in ctx["control_keys"] else ())
        total += len(BE.inside(ln, lo, hi))
        recalled += len(cov)
        c["M_notes"] += len(BE.inside(ln, lo, hi))
        c["M_recalled"] += len(cov)
        c["M_same_only"] += len(same - other)
        c["M_other_only"] += len(other - same)
        c["M_both"] += len(same & other)
        c["M_notes_free"] += len(tot_free)
        c["M_recalled_free"] += len(cov_free)
        c["M_control"] += len(cov_ctrl)
    if cur_units:
        c["M_eps_with_units"] += 1
        c["M_unit_recalled"] += bool((cur_units | {(a, _inverted(b)) for a, b in cur_units}) & ctx["earlier_units"])
        c["M_unit_control"] += bool(cur_units & ctx["control_units"])
    return recalled / total if total else None


def _remember(seg: dict, lo: Fraction, hi: Fraction, memory: dict, ctx: dict) -> None:
    for o, ln in seg["lines"].items():
        for (_i, g, st, scale) in _windows(ln, lo, hi):
            if not scale:
                memory[(g, st)].add(o)
                memory[(g, _inverted(st))].add(o)
        ctx["earlier_units"].update(_lap_units(ln, lo, hi, ctx["units"]))


def measure_movement(job: tuple) -> dict | None:
    """One movement's rest and recall counters: {'pop', 'bwv', 'C': {counter: int}, 'per_episode': [recalled share
    per middle episode holding a figure], 'memory_control', 'unit_control': the control movements' IDs}."""
    row, pop, memory_row, unit_row = job
    conn = sqlite3.connect(BE.DB, uri=True)
    seg = segment(conn, row)
    if seg is None:
        return None
    memory_ctrl = segment(conn, memory_row) if memory_row is not None else None
    unit_ctrl = segment(conn, unit_row) if unit_row is not None else None
    ctx = {"units": _units(seg["bar"], seg["beat"]), "source_keys": _source_keys(seg["sources"]),
           "control_keys": _figure_keys(memory_ctrl) if memory_ctrl else set(),
           "control_units": _unit_keys(unit_ctrl) if unit_ctrl else set(), "earlier_units": set()}
    c: Counter = Counter()
    per_episode: list[float] = []
    memory: dict = defaultdict(set)
    for (lo, hi, kind, nxt) in seg["eps"]:
        if kind == "middle":
            c["episodes"] += 1
            _rest_reads(seg, lo, hi, nxt, c)
            share = _recall_reads(seg, lo, hi, memory, ctx, c)
            per_episode.extend([share] if share is not None else [])
        _remember(seg, lo, hi, memory, ctx)
    return {"pop": pop, "bwv": seg["bwv"], "C": dict(c), "per_episode": per_episode,
            "memory_control": memory_row[0] if memory_ctrl is not None else None,
            "unit_control": unit_row[0] if unit_ctrl is not None else None}


def _jobs(conn: sqlite3.Connection) -> list[tuple]:
    """Per movement of POPULATIONS: (row, pop, the memory control, the lap-unit control). The memory control is the
    next movement of the population from another work (rd_db_extra); the unit control a movement of the same metre from
    another work, of the same population first, else of CONTROL_POOL in order (rd_db_extra2)."""
    rows_by_pop = {pop: conn.execute(BE._MOV.format(where=BE.POPS[pop])).fetchall() for pop in CONTROL_POOL}
    everyone = [(pop, r) for pop in CONTROL_POOL for r in rows_by_pop[pop]]
    jobs = []
    for pop in POPULATIONS:
        rows = rows_by_pop[pop]
        for i, row in enumerate(rows):
            others = rows[i + 1:] + rows[:i]
            memory = next((r for r in others if r[2] != row[2]), None)
            metre = (row[4], row[5])
            same_pop = [r for r in others if r[2] != row[2] and (r[4], r[5]) == metre]
            other_pop = [r for p, r in everyone if r[2] != row[2] and (r[4], r[5]) == metre and p != pop]
            jobs.append((row, pop, memory, (same_pop or other_pop or [None])[0]))
    return jobs


@functools.cache
def corpus_pass() -> tuple:
    """Every movement's counters, read once per process on WORKERS workers (rests() and recall() share it)."""
    conn = sqlite3.connect(BE.DB, uri=True)
    with Pool(WORKERS) as pool:
        out = pool.map(measure_movement, _jobs(conn), chunksize=1)
    return tuple(r for r in out if r is not None)


def _pooled(pop: str) -> tuple[Counter, list[float], int]:
    c: Counter = Counter()
    per_episode: list[float] = []
    movements = 0
    for r in corpus_pass():
        if r["pop"] == pop:
            c.update(r["C"])
            per_episode += r["per_episode"]
            movements += 1
    return c, per_episode, movements


# ---------------------------------------------------------------- 2. rests

def _rest_population(pop: str) -> dict:
    c, _, movements = _pooled(pop)
    out: dict = {"movements": movements, "episodes": c["episodes"],
                 "any_part_rests_2_beats": ratio(c["R_any_part_rests_2"], c["R_episodes"]),
                 "with_next_entry": c["R_with_next"]}
    for tag in ("next", "other"):
        n = c[f"R_{tag}_parts"]
        out[tag] = {read: ratio(c[f"R_{tag}_{read}"], n) for read in
                    ("rests_1", "rests_2", "last_beat", "last_2_beats", "last_bar", "start_silent")}
    return out


def rests() -> dict:
    """Per population, how the part stating the NEXT entry rests in a middle episode, against the other parts (an
    episode ending at an entry; n = parts read).

    Returns {pop: {'movements': int, 'episodes': int (middle), 'with_next_entry': int,
        'any_part_rests_2_beats': {'k', 'n', 'share'} (episodes in which some part is silent 2+ whole beats),
        'next' | 'other': {
            'rests_1' | 'rests_2': {'k', 'n', 'share'} (silent 1+ / 2+ consecutive beats anywhere in the episode),
            'last_beat' | 'last_2_beats' | 'last_bar': (silent the episode's last beat / 2 beats / whole last bar),
            'start_silent': (silent at the episode's first mid-beat)}}}.
    A beat is silent when the part sounds nothing at its middle; the last beats count back from the entry."""
    return {pop: _rest_population(pop) for pop in POPULATIONS}


# ---------------------------------------------------------------- 3. recall

def _recall_population(pop: str) -> dict:
    c, per_episode, movements = _pooled(pop)
    classes = Counter(recall_class(x) for x in per_episode)
    returns = ratio(classes["return"], len(per_episode))
    return {
        "movements": movements, "episodes": c["episodes"], "episodes_read": len(per_episode),
        "recalled": ratio(c["M_recalled"], c["M_notes"]),
        "control_other_movement": ratio(c["M_control"], c["M_notes"]),
        "recalled_outside_sources": ratio(c["M_recalled_free"], c["M_notes_free"]),
        "per_episode_p10_p50_p90": [round(q(per_episode, p), SHARE_DIGITS) for p in (0.1, 0.5, 0.9)],
        "half_recalled": returns, "tenth_recalled": ratio(classes["new"], len(per_episode)),
        "recalled_from": {"same_part_only": ratio(c["M_same_only"], c["M_recalled"]),
                          "other_part_only": ratio(c["M_other_only"], c["M_recalled"]),
                          "both": ratio(c["M_both"], c["M_recalled"])},
        "lap_unit_recalled": ratio(c["M_unit_recalled"], c["M_eps_with_units"]),
        "lap_unit_control": ratio(c["M_unit_control"], c["M_eps_with_units"]),
        "return_share": returns["share"],
    }


def recall() -> dict:
    """Per population, design S8.5.7's new-or-return facts: middle-episode notes covered by RECALL_WINDOW-note figures
    (same rhythm, same diatonic steps, direct or inverted, any part; plain scales excluded) heard in an EARLIER episode
    of any kind of the same movement.

    Returns {pop: {'movements': int, 'episodes': int (middle), 'episodes_read': int (holding a whole figure: the n of
        the per-episode reads),
        'recalled': {'k', 'n', 'share'} (notes), 'control_other_movement': (the same notes covered by another work's
        episode figures: chance), 'recalled_outside_sources': (figures whose first 5 notes are no subject / CS window),
        'per_episode_p10_p50_p90': [float x 3],
        'half_recalled' | 'tenth_recalled': {'k', 'n', 'share'} (episodes at least RETURN_AT / at most NEW_AT recalled),
        'recalled_from': {'same_part_only' | 'other_part_only' | 'both': {'k', 'n', 'share'}} (recalled notes),
        'lap_unit_recalled' | 'lap_unit_control': {'k', 'n', 'share'} (episodes whose lap unit recurs from an earlier
        episode / from a metre-matched other work),
        'return_share': float (= half_recalled.share)}}."""
    return {pop: _recall_population(pop) for pop in POPULATIONS}


def main() -> int:
    result = {"imitations": imitations(), "rests": rests(), "recall": recall()}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(result, indent=1), encoding="utf-8")
    print(json.dumps(result, indent=1))
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
