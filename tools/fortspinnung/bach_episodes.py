# lawcheck: M008 a measurement script: one function per statistic (analysis tool, operator ruling 2026-08-18)
"""J. S. Bach's EPISODES, measured for the Fortspinnung design (nvoice-remaining step 2, 2026-10-04).

SEGMENTATION. The subject is the corpus's own opening read (`extract_subject_openings.opening_of`, IMITATED only): the
subject part's single line up to `answer_onset`. An ENTRY is a full statement of it in any part: a window whose attack
gaps equal the subject's (all but the first, which a tied entry may shorten) and whose semitone intervals keep the
subject's direction and lie within one semitone of it (a diatonic transposition), the first within three (a tonal
answer), at most one other within three (an alteration), over the subject's first max(5, 3/4 of its notes). A
statement spans [onset, onset + subject length). An EPISODE is a gap between merged statements of at least half a bar;
before every part has entered it is an EXPOSITION link, after the last statement the CODA (both kept apart).

PER EPISODE: length; per part attacks / density / sounding / held / stepwise; roles by attack count (LEADER, FOLLOWER,
the rest OTHER); MATERIAL per note from 5-note windows matched against the subject head (first half), tail (second
half) and countersubject (the subject part under the answer), direct or inverted, at value or in diminution /
augmentation -- a window that is a plain stepwise run of equal values is GENERIC (it matches any scale); LAPS: a unit
(beat / half bar / bar) restated at least twice in a row in one part (same rhythm, intervals within a semitone), its
lap count, its diatonic step per lap and what follows (a half-unit restating its first half = SHRINK); IMITATION
between parts inside the episode (a 5-note window restated by another part, its delay and interval); MOTION of leader
against follower (contrary / similar / oblique); SUSPENSIONS (a note held into a strong beat, dissonant there, stepping
down a semitone or tone); HARMONY (tHarmony roots at half bars: the folded step; the key at either end); THINNING
(parts sounding per beat, a part resting a beat or more).

  .venv\\Scripts\\python.exe tools\\fortspinnung\\bach_episodes.py [--movement ID --debug]
"""
from __future__ import annotations

import json
import math
import sqlite3
import statistics
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

from analysis.device.countersubject_types import CsMovementRow
from analysis.device.extract_subject_extent import beat_of
from analysis.device.extract_subject_openings import OpeningNote, opening_of, parts_of, single_line_prefix
from analysis.device.extract_subject_openings_io import _notes, _one_key
from analysis.io.canonical_grid import movement_grid
from common.constants import HEAD_IMITATED

DB = "file:D:/projects/serenda/corpus/canonical.db?mode=ro"
OUT = Path(__file__).resolve().parents[2] / "output" / "fortspinnung"
_ACT = "(select count(*) from tActuator a where a.movement = m.ID)"
POPS: dict[str, str] = {
    "wtc4": f"cast(w.catalog_number as integer) between 846 and 893 and m.title like '%ug%' and {_ACT} = 4",
    "wtc3": f"cast(w.catalog_number as integer) between 846 and 893 and m.title like '%ug%' and {_ACT} = 3",
    "sinfonias": "cast(w.catalog_number as integer) between 787 and 801",
    "organ_trios": "w.catalog_number in ('525','526','527','528','529','530')",
    "trio_sonatas": "m.ID in (995, 996, 997, 998, 1035, 1036, 1037, 1038)",
    "inventions": "cast(w.catalog_number as integer) between 772 and 786",
}
_MOV = """SELECT m.ID, w.catalog, w.catalog_number, m.title, m.time_num, m.time_den, m.origin_tick, f.ppq, m.key,
       w.work_key, (SELECT COUNT(*) FROM tMovementMetre mm WHERE mm.movement = m.ID)
FROM tMovement m JOIN tFile f ON f.ID = m.file JOIN tWork w ON w.ID = f.work
WHERE m.preferred = 1 AND w.catalog = 'BWV' AND {where} ORDER BY CAST(w.catalog_number AS INTEGER), m.ordinal, m.ID"""
SEMI_TO_STEP = {0: 0, 1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: -3, 8: -2, 9: -2, 10: -1, 11: -1}
WIN = 5
Line = tuple  # tuple[OpeningNote, ...]


# ---------------------------------------------------------------- reading

def lines_of(parts: dict) -> dict[int, Line]:
    """Each part's top line (the highest note of each attack), duplicates of an earlier part dropped (the organ
    trios' pedal is recorded three times, two at pitch and one an octave up)."""
    out: dict[int, Line] = {}
    seen: set = set()
    for ordinal, attacks in sorted(parts.items()):
        line = tuple(at[0] for at in attacks)
        key = tuple((n.onset, n.midi % 12) for n in line)
        if key in seen or len(line) < WIN:
            continue
        seen.add(key)
        out[ordinal] = line
    return out


def answer_onset_of(opening, parts: dict, lines: dict[int, Line]) -> Fraction:
    """The answer's onset: the first restatement, in another part, of the subject's first five notes -- equal attack
    gaps after the first, equal diatonic intervals except ONE that may differ by a step (a tonal mutation, at ANY of
    the four intervals: BWV 847's answer is mutated at its third) -- no later than the corpus reader's own answer
    (whose test allows the mutation at the first interval only)."""
    head = single_line_prefix(parts[opening.part_ordinal])[:WIN]
    best = opening.answer_onset
    for ordinal, line in lines.items():
        if ordinal == opening.part_ordinal:
            continue
        for i in range(len(line) - WIN + 1):
            w = line[i:i + WIN]
            if head[0].onset < w[0].onset < best and is_statement(w, head):
                best = w[0].onset
                break
    return best


def subject_of(parts: dict, opening, answer: Fraction) -> Line | None:
    line = single_line_prefix(parts[opening.part_ordinal])
    subject = tuple(n for n in line if n.onset < answer)
    return subject if len(subject) >= WIN else None


def countersubject_of(opening, lines: dict[int, Line], answer: Fraction, length: Fraction) -> Line:
    line = lines.get(opening.part_ordinal, ())
    lo, hi = answer, answer + length
    return tuple(n for n in line if lo <= n.onset < hi)


# ---------------------------------------------------------------- matching

def gaps(notes) -> list[Fraction]:
    return [b.onset - a.onset for a, b in zip(notes, notes[1:])]


def semis(notes) -> list[int]:
    return [b.midi - a.midi for a, b in zip(notes, notes[1:])]


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def is_statement(window, subject) -> bool:
    """The same attack gaps after the first, the same contour after the first interval, and every note's DIATONIC
    offset from the first note within a step of the subject's (a tonal mutation moves one note, or the notes after
    it, by a step -- and bends both intervals around it, so single intervals cannot be compared)."""
    if gaps(window)[1:] != gaps(subject)[1:]:
        return False
    if any(_sign(a) != _sign(b) for a, b in zip(semis(window)[1:], semis(subject)[1:])):
        return False
    return all(abs((w.pos - window[0].pos) - (s.pos - subject[0].pos)) <= 1 for w, s in zip(window, subject))


PROBE_MIN, PROBE_MAX = 6, 12


def entries(lines: dict[int, Line], subject: Line) -> list[tuple[Fraction, int]]:
    """Full statements: the subject's first half, 6 to 12 notes -- longer than the 4-5-note head fragments episodes
    sequence, short enough that a codetta before the answer or a long chromatic subject (BWV 868, 869) still matches."""
    k = min(len(subject), PROBE_MAX, max(PROBE_MIN, math.ceil(len(subject) / 2)))
    probe = subject[:k]
    found: list[tuple[Fraction, int]] = []
    for ordinal, line in lines.items():
        last = None
        for i in range(len(line) - k + 1):
            if last is not None and line[i].onset < last:
                continue
            if is_statement(line[i:i + k], probe):
                found.append((line[i].onset, ordinal))
                last = line[i + k - 1].onset
    return sorted(found)


def cell_match(window, cell, *, invert: bool, scale: Fraction) -> bool:
    if [g * scale for g in gaps(cell)] != gaps(window):
        return False
    target = [-x if invert else x for x in semis(cell)]
    got = semis(window)
    return all(_sign(a) == _sign(b) and abs(a - b) <= 1 for a, b in zip(got, target))


def generic(window) -> bool:
    g, s = gaps(window), semis(window)
    return len(set(g)) == 1 and all(1 <= abs(x) <= 2 for x in s) and len({_sign(x) for x in s}) == 1


def material(notes: Line, sources: dict[str, Line]) -> list[str]:
    """Per note: the first source a 5-note window through it matches ('head', 'tail', 'cs', with '~inv' / '~dim' /
    '~aug' suffixes, '+generic' when the window is a plain scale run), else 'free'."""
    label: list[str | None] = [None] * len(notes)
    windows = [(name, src[j:j + WIN]) for name, src in sources.items() for j in range(len(src) - WIN + 1)]
    for i in range(len(notes) - WIN + 1):
        w = notes[i:i + WIN]
        hit = None
        for name, cell in windows:
            for invert in (False, True):
                for scale, tag in ((Fraction(1), ""), (Fraction(1, 2), "~dim"), (Fraction(2), "~aug")):
                    if cell_match(w, cell, invert=invert, scale=scale):
                        hit = name + ("~inv" if invert else "") + tag + ("+generic" if generic(w) else "")
                        break
                if hit:
                    break
            if hit:
                break
        if hit:
            for j in range(i, i + WIN):
                if label[j] is None or label[j].endswith("+generic"):
                    label[j] = hit
    return [lab or "free" for lab in label]


# ---------------------------------------------------------------- per-episode reads

def inside(line: Line, lo: Fraction, hi: Fraction) -> Line:
    return tuple(n for n in line if lo <= n.onset < hi)


def covered(line: Line, lo: Fraction, hi: Fraction, *, at_least: Fraction = Fraction(0)) -> Fraction:
    return sum((max(Fraction(0), min(n.end, hi) - max(n.onset, lo)) for n in line
                if n.end - n.onset >= at_least), Fraction(0))


def sounding_at(line: Line, t: Fraction):
    return next((n for n in line if n.onset <= t < n.end), None)


def unit_at(line: Line, t: Fraction, u: Fraction) -> Line:
    notes = inside(line, t, t + u)
    return notes if len(notes) >= 2 and notes[0].onset == t else ()


def same_shape(a: Line, b: Line) -> bool:
    if len(a) != len(b):
        return False
    if [n.onset - a[0].onset for n in a] != [n.onset - b[0].onset for n in b]:
        return False
    return all(_sign(x) == _sign(y) and abs(x - y) <= 1 for x, y in zip(semis(a), semis(b)))


def lap_runs(line: Line, lo: Fraction, hi: Fraction, units: list[Fraction]) -> list[dict]:
    notes = inside(line, lo, hi)
    runs: list[dict] = []
    i = 0
    while i < len(notes):
        t = notes[i].onset
        best = None
        for u in units:
            first = unit_at(line, t, u)
            if not first or t + 2 * u > hi:
                continue
            laps, starts = 1, [t]
            while t + (laps + 1) * u <= hi and same_shape(first, unit_at(line, t + laps * u, u)):
                starts.append(t + laps * u)
                laps += 1
            if laps >= 2 and (best is None or laps * u > best[1] * best[0] or (laps * u == best[1] * best[0] and u < best[0])):
                best = (u, laps, starts)
        if best is None:
            i += 1
            continue
        u, laps, starts = best
        firsts = [unit_at(line, s, u)[0] for s in starts]
        steps = [b.pos - a.pos for a, b in zip(firsts, firsts[1:])]
        end = t + laps * u
        half = unit_at(line, end, u / 2)
        head = unit_at(line, t, u / 2)
        if half and head and same_shape(head, half):
            nxt = "shrink"
        elif end >= hi - u / 4:
            nxt = "episode_end"
        else:
            nxt = "other"
        runs.append({"at": float(t), "unit": float(u), "laps": laps, "steps": steps, "next": nxt})
        while i < len(notes) and notes[i].onset < end:
            i += 1
    return runs


def imitations(lines: dict[int, Line], lo: Fraction, hi: Fraction, bar: Fraction, beat: Fraction) -> list[dict]:
    out: list[dict] = []
    for a, la in lines.items():
        na = inside(la, lo, hi)
        for b, lb in lines.items():
            if a == b:
                continue
            nb = inside(lb, lo, hi + bar)
            best = None
            for i in range(len(na) - WIN + 1):
                w = na[i:i + WIN]
                for j in range(len(nb) - WIN + 1):
                    d = nb[j].onset - w[0].onset
                    if d <= 0 or d > bar:
                        continue
                    v = nb[j:j + WIN]
                    if generic(w):   # a plain scale echoes any scale: not imitation (the critique's M5)
                        continue
                    if gaps(v) == gaps(w) and all(_sign(x) == _sign(y) and abs(x - y) <= 1 for x, y in zip(semis(v), semis(w))):
                        if best is None or d < best[0]:
                            best = (d, v[0].pos - w[0].pos)
            if best:
                out.append({"leader": a, "follower": b, "delay_beats": float(best[0] / beat), "interval": best[1]})
    return out


def motion(la: Line, lb: Line, lo: Fraction, hi: Fraction) -> Counter:
    times = sorted({n.onset for n in inside(la, lo, hi)} | {n.onset for n in inside(lb, lo, hi)})
    c: Counter = Counter()
    prev = None
    for t in times:
        x, y = sounding_at(la, t), sounding_at(lb, t)
        cur = None if x is None or y is None else (x.midi, y.midi)
        if prev and cur:
            dx, dy = _sign(cur[0] - prev[0]), _sign(cur[1] - prev[1])
            if dx and dy:
                c["contrary" if dx != dy else "similar"] += 1
            elif dx or dy:
                c["oblique"] += 1
        prev = cur
    return c


def interlock(follower: Line, leader: Line, lo: Fraction, hi: Fraction) -> float | None:
    """The share of the follower's attacks struck WITH a leader attack (1 = lockstep, 0 = fully interlocked)."""
    f = inside(follower, lo, hi)
    lead = {n.onset for n in inside(leader, lo, hi)}
    return (sum(1 for n in f if n.onset in lead) / len(f)) if f else None


def strong_beats(lo: Fraction, hi: Fraction, bar: Fraction, num: int) -> list[Fraction]:
    step = bar / 2 if num % 2 == 0 else bar   # lawcheck: L028 a metre numerator's parity picks the strong-beat grid (duple vs triple), Bach's metre as read
    t = math.ceil(lo / step) * step
    out = []
    while t < hi:
        out.append(Fraction(t))
        t += step
    return out


def suspensions(lines: dict[int, Line], lo: Fraction, hi: Fraction, bar: Fraction, num: int) -> Counter:
    c: Counter = Counter()
    for t in strong_beats(lo, hi, bar, num):
        sounding = {o: sounding_at(ln, t) for o, ln in lines.items()}
        sounding = {o: n for o, n in sounding.items() if n is not None}
        if len(sounding) < 2:
            continue
        bass = min(n.midi for n in sounding.values())
        for o, n in sounding.items():
            if n.onset >= t:
                continue
            others = [m for p, m in sounding.items() if p != o]
            diss = any(abs(n.midi - m.midi) % 12 in (1, 2, 10, 11) for m in others) or (
                n.midi > bass and (n.midi - bass) % 12 == 5)
            if not diss:
                continue
            after = next((m for m in lines[o] if m.onset > n.onset), None)
            if after is not None and 1 <= n.midi - after.midi <= 2 and after.onset <= t + bar / 2:
                c[o] += 1
    return c


def harmony(conn, movement: int, lo: Fraction, hi: Fraction, half: Fraction) -> dict:
    rows = conn.execute("select onset, root_pc, local_key from tHarmony where movement = ? order by onset",
                        (movement,)).fetchall()

    def at(t: Fraction):
        cur = None
        for onset, root, key in rows:
            if Fraction(onset).limit_denominator(64) <= t:
                cur = (root, key)
            else:
                break
        return cur

    roots = []
    t = lo
    while t < hi:
        r = at(t)
        if r:
            roots.append(r[0])
        t += half
    steps = [SEMI_TO_STEP[(b - a) % 12] for a, b in zip(roots, roots[1:])]
    k0, k1 = at(lo), at(hi - Fraction(1, 64))
    return {"steps": steps, "key_from": k0[1] if k0 else None, "key_to": k1[1] if k1 else None}


def thinning(lines: dict[int, Line], lo: Fraction, hi: Fraction, beat: Fraction) -> dict:
    counts = []
    t = lo
    while t < hi:
        counts.append(sum(1 for ln in lines.values() if sounding_at(ln, t + beat / 2) is not None))
        t += beat
    rests = {}
    for o, ln in lines.items():
        longest, t, run = Fraction(0), lo, Fraction(0)
        while t < hi:
            run = run + beat if sounding_at(ln, t + beat / 2) is None else Fraction(0)
            longest = max(longest, run)
            t += beat
        rests[o] = float(longest / beat)
    q = max(1, len(counts) // 4)
    return {"parts_per_beat": counts, "first_half": statistics.mean(counts[:max(1, len(counts) // 2)]),
            "last_quarter": statistics.mean(counts[-q:]), "longest_rest_beats": rests}


def part_stats(line: Line, lo: Fraction, hi: Fraction, beat: Fraction, mat: list[str]) -> dict:
    notes = inside(line, lo, hi)
    span = hi - lo
    s = semis(notes)
    holds = [float((n.end - n.onset) / beat) for n in notes]
    # The WRIGGLE read (trio_continuo S9 / the critique's M5): windows of 8 consecutive attacks whose whole span stays
    # inside a fifth (<= 7 semitones), as a share of the part's 8-note windows.
    spans8 = [max(n.midi for n in notes[i:i + 8]) - min(n.midi for n in notes[i:i + 8]) for i in range(len(notes) - 7)]
    return {"mean_midi": statistics.mean(n.midi for n in notes) if notes else None,
            "inside_fifth": (sum(1 for s_ in spans8 if s_ <= 7) / len(spans8)) if spans8 else None,
            "span8": statistics.median(spans8) if spans8 else None,
            "leaps": (sum(1 for x in s if abs(x) >= 5) / len(s)) if s else None,
            "attacks": len(notes), "per_beat": float(len(notes) / (span / beat)),
            "sounding": float(covered(line, lo, hi) / span),
            "held": float(covered(line, lo, hi, at_least=2 * beat) / span),
            "stepwise": (sum(1 for x in s if 1 <= abs(x) <= 2) / len(s)) if s else None,
            "holds_beats": holds, "material": dict(Counter(mat))}


# ---------------------------------------------------------------- driver

def beat_grind(lines: dict[int, Line], lo: Fraction, hi: Fraction, beat: Fraction, strong: Fraction) -> Counter:
    """Every BEAT of the episode, every pair of UPPER parts sounding there (the lowest sounding part left out): the
    pair's interval class (`dis_semitone` 1/11, `dis_tone` 2/10, else `cons`), split by how it arrives -- `struck`
    (both attacked on the beat) or `held` (one sounding from before it, a suspension's shape). Bob's FLAW on the walked
    episodes (design_fortspinnung.md S8.14.11-12): the upper figure grinding in sevenths and ninths on the beat."""
    c: Counter = Counter()
    t = math.ceil(lo / beat) * beat
    while t < hi:
        sounding = [n for n in (sounding_at(ln, t) for ln in lines.values()) if n is not None]
        strength = "strong" if t % strong == 0 else "weak"
        if len(sounding) >= 3:
            bass, *uppers = sorted(sounding, key=lambda n: n.midi)
            for i, a in enumerate(uppers):
                for b in uppers[i + 1:]:
                    ic = abs(a.midi - b.midi) % 12
                    cls = "dis_semitone" if ic in (1, 11) else "dis_tone" if ic in (2, 10) else "cons"
                    how = "struck" if a.onset == t and b.onset == t else "held"
                    c[f"{cls}_{how}"] += 1
                # The upper part against the BASS: 2nd/7th/9th, by which of the two arrives on the beat.
                ic = (a.midi - bass.midi) % 12
                cls = "dis" if ic in (1, 2, 10, 11) else "cons"
                how = ("struck" if a.onset == t and bass.onset == t else "upper_held" if bass.onset == t
                       else "bass_held" if a.onset == t else "both_held")
                c[f"bass_{strength}_{cls}_{how}"] += 1
        t += beat
    return c


def measure(conn, row, pop: str, debug: bool) -> dict:
    mid, catalog, number, title, num, den, origin, ppq, key, work_key, changes = row
    base = {"movement": mid, "bwv": number, "title": title, "pop": pop}
    label = next((lab for lab in (key, work_key) if _one_key(lab)), None)
    if label is None:
        # The Musical Offering's trio carries no movement or work key: its own first harmony window names it.
        first = conn.execute("select local_key from tHarmony where movement = ? order by onset limit 1", (mid,)).fetchone()
        label = first[0] if first and _one_key(first[0]) else None
        base["key_from_harmony"] = label
    notes = _notes(conn, int(mid))
    if not notes or label is None:
        return {**base, "skip": "no notes or no key"}
    if changes:
        return {**base, "skip": "metre changes"}
    crow = CsMovementRow(label=f"BWV {number} {title}", time_num=int(num), time_den=int(den),
                         origin_tick=int(origin), ppq=int(ppq), key_label=label, metre_changes=int(changes))
    opening = opening_of(crow, notes, bwv=str(number), title=title or "", metre=movement_grid(conn, int(mid)).metre)
    if isinstance(opening, str) or opening.selection != HEAD_IMITATED or opening.answer_onset is None:
        return {**base, "skip": f"not imitated: {opening if isinstance(opening, str) else opening.selection}"}
    parts = parts_of(crow, notes)
    lines = lines_of(parts)
    answer = answer_onset_of(opening, parts, lines)
    subject = subject_of(parts, opening, answer)
    if subject is None:
        return {**base, "skip": "subject under 5 notes"}
    bar, beat = Fraction(int(num), int(den)), beat_of(int(num), int(den))
    length = answer - subject[0].onset
    found = entries(lines, subject)
    spans = []
    for onset, _o in found:
        if spans and onset <= spans[-1][1]:
            spans[-1][1] = max(spans[-1][1], onset + length)
        else:
            spans.append([onset, onset + length])
    end = max(n.end for ln in lines.values() for n in ln)
    # The exposition ends when every part that ever states the subject has entered (a trio's bass may never state it),
    # or at the first part's SECOND entry, whichever is first (a missed exposition entry must not stretch it).
    first_in: dict[int, Fraction] = {}
    repeat_at = None
    for onset, o in found:
        if o in first_in and repeat_at is None:
            repeat_at = onset
        first_in.setdefault(o, onset)
    candidates = [t for t in (max(first_in.values()) if len(first_in) >= 2 else None, repeat_at) if t is not None]
    all_in = min(candidates) if candidates else None
    sources = {"head": subject[:math.ceil(len(subject) / 2)], "tail": subject[len(subject) // 2:],
               "cs": countersubject_of(opening, lines, answer, length)}
    units = [bar, bar / 2, beat] if bar / 2 != beat else [bar, beat]
    eps = []
    gaps_ = [(a[1], b[0]) for a, b in zip(spans, spans[1:])] + [(spans[-1][1], end)]
    for lo, hi in gaps_:
        if hi - lo < bar / 2:
            continue
        kind = "coda" if hi == end else ("exposition" if all_in is None or lo < all_in else "middle")
        mats = {o: material(inside(ln, lo, hi), sources) for o, ln in lines.items()}
        stats = {o: part_stats(ln, lo, hi, beat, mats[o]) for o, ln in lines.items()}
        order = sorted(stats, key=lambda o: -stats[o]["attacks"])
        leader, follower = order[0], order[1]
        susp = suspensions(lines, lo, hi, bar, int(num))
        eps.append({
            "lo": float(lo), "hi": float(hi), "bars": float((hi - lo) / bar), "kind": kind,
            "bar_from": float(lo / bar) + 1, "roles": {"leader": leader, "follower": follower, "others": order[2:]},
            "parts": stats, "density_ratio": stats[leader]["attacks"] / max(1, stats[follower]["attacks"]),
            "interlock": interlock(lines[follower], lines[leader], lo, hi),
            "laps": {o: lap_runs(ln, lo, hi, units) for o, ln in lines.items()},
            "imitation": imitations(lines, lo, hi, bar, beat),
            "motion": dict(motion(lines[leader], lines[follower], lo, hi)),
            "suspensions": {o: susp.get(o, 0) for o in lines},
            "harmony": harmony(conn, int(mid), lo, hi, bar / 2),
            "thinning": thinning(lines, lo, hi, beat),
            "beat_grind": dict(beat_grind(lines, lo, hi, beat, bar / 2 if int(num) % 2 == 0 else bar)),  # lawcheck: L028 a metre numerator's parity picks the strong-beat grid, as strong_beats
        })
    out = {**base, "metre": f"{num}/{den}", "parts": len(lines), "subject_notes": len(subject),
           "subject_length_bars": float(length / bar), "entries": [(float(o / bar) + 1, p) for o, p in found],
           "episodes": eps}
    if debug:
        print(json.dumps({k: v for k, v in out.items() if k != "episodes"}, indent=1))
        for e in eps:
            print(f"  episode bars {e['bar_from']:.2f} +{e['bars']:.2f} {e['kind']} roles {e['roles']} "
                  f"laps {[(o, [(r['unit'], r['laps'], r['steps'], r['next']) for r in rs]) for o, rs in e['laps'].items() if rs]}"
                  f" imit {[(i['leader'], i['follower'], i['delay_beats'], i['interval']) for i in e['imitation']]}"
                  f" mat {[(o, s['material']) for o, s in e['parts'].items()]} harm {e['harmony']['steps']}")
    return out


def main(argv: list[str]) -> int:
    conn = sqlite3.connect(DB, uri=True)
    debug = "--debug" in argv
    only = int(argv[argv.index("--movement") + 1]) if "--movement" in argv else None
    results = []
    for pop, where in POPS.items():
        for row in conn.execute(_MOV.format(where=where)).fetchall():
            if only is not None and row[0] != only:
                continue
            results.append(measure(conn, row, pop, debug))
    if only is None:
        (OUT / "bach_episodes.json").write_text(json.dumps(results, indent=1, default=str), encoding="utf-8")
        print(f"wrote {OUT / 'bach_episodes.json'}: {len(results)} movements")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
