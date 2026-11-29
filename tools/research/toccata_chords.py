# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as
# one report; cutting it at a statement count would scatter them away from the report.

"""How, why and when Bach's keyboard toccatas BWV 910-916 strike chords (docs/Tier3_Design/toccata/toccata_chords.md).

    .venv\\Scripts\\python.exe tools\\research\\toccata_chords.py summary|fugue|strikes [--section 911/2] [--db <canonical.db>]
    .venv\\Scripts\\python.exe tools\\research\\toccata_chords.py ours --note <a.note> <b.note> --trace <a.trace> <b.trace>

`ours` reads OUR fugues as `fugue` reads Bach's (`_ours`: our notes, and the plan's cadences, entries and episodes in
place of `tCadence` and `tTheme`; docs/Tier3_Design/toccata/toccata_implement.md S1).

Every section of S2.2 (`toccata_measure.SECTIONS`) is read, and 912's two stored movements beside them as their own
rows (stored incomplete: never pooled into a kind). A movement is read whole (`toccata_t2_study._load`, bars 1 to its
last), so a run, a rest or a pedal crossing a section cut is seen on both sides; the strikes are then cut by bar.

A STRIKE is one moment of the merged surface (every actuator: an actuator is MIDI order, not a voice or a hand) at
which notes are attacked. Onsets are merged exactly, and a ROLL is gathered into one strike: consecutive onsets each
at most `_ROLL_GAP` (20 ticks at ppq 480) after the one before, every note of them still sounding at the last. That
is the MIDI's own spelling of an arpeggiated chord (910/3 b65, 911/2 b141, 915/3 b111 and b115, ...); a written
trill at the same stagger releases each note before the next and stays a line. Its SIZE is its distinct pitches.
A STRUCK CHORD is a strike of at least `_CHORD_MIN` (3, toccata_t2_study's); a DOUBLE STOP one of exactly 2.

`summary` prints, per section kind (and per 912 movement):
  WHERE  strikes a bar, per section and per kind;
  WHEN   the metric place (downbeat, the 4/4 half bar, another beat, a half beat, finer), after a rest (the surface
         silent for `_REST` before it), as an anacrusis (on the bar's last beat, the next strike on the downbeat), and
         CHAINS (consecutive strikes with no other onset between) with their inter-strike rhythm;
  HOW    size, span, the hand split (the widest gap between neighbours when it is an octave or more), doubling (the
         doubled pitch class as a member of the `tHarmony` chord), spacing (CLOSE when everything above the bass lies
         within an octave), the top and bass as degrees of the local key, the MIDI gate in beats (a gate, not
         notation: `durationDoubt` concerns the IOI `Duration`, which is not read), and the rolls;
  WHY    the `tHarmony` span sounding at the strike (root degree in its local key, quality, inversion, function), and
         every strike's TAGS and FUNCTION (the first tag of `_PRIORITY`):
           END       in the section's last `_CLOSE_BARS` bars (toccata_measure's close);
           START     in the section's first bar;
           ARRIVAL   at a `tCadence` arrival (its onset);
           APPROACH  within `_APPROACH` of a bar before an arrival (the penultimate dominant, the pre-dominant);
           LANDING   a run (`_RUN_MIN` single-note attacks at an IOI of at most `_RUN_IOI`, toccata_t2_study's)
                     flows straight into it;
           UNDER     a run starts within a beat after it while two or more of its notes still sound (the chord held
                     under a recitative line, or the tutti under the concerto's solo);
           PEDAL     its bass is the lowest sounding pitch through a stretch of at least `_PEDAL_BARS` bar;
           CHAIN     one of two or more consecutive strikes (a homorhythmic block);
           BODY      in a bar striking `_CHORDAL_STRUCK` chords or more (toccata_t2_study's CHORDAL bar): a beat of a
                     chordal body, the parts moving between its strikes;
           ISOLATED  none of these: one strike where the lines happen to attack together.
         Also: every cadence arrival, struck (3+), double, or single; and every run, what it lands on.
`fugue`  per fugue: where its strikes fall (FINAL bars, EXPOSITION up to the first entry of the last part to enter,
         an ENTRY head or an EPISODE by `tTheme`, else OTHER), and question 5: are its strikes only at cadences and
         the final bars? Asked of all strikes, of the strikes larger than three notes, and of THICK strikes (one
         actuator attacks two notes or more: a part splits into a chord).
`strikes` one line per strike of one section (`--section 911/2` or `911/1:5`, the section starting at bar 5).

Reads the corpus as fixed on 2026-10-06 (toccata.md S8). Exit code 0 always: a measurement.
"""

import argparse
import sqlite3
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from analysis.io.corpus_reader import pitch_name
import note_movement
import note_plan
from mine_cello_prelude_figures import Section
from toccata_measure import _CLOSE_BARS, SECTIONS
from toccata_t1_study import _DB, _MEMBER, _tonic
from toccata_t2_study import _CHORD_MIN, _CHORDAL_STRUCK, _DEGREE, _RUN_IOI, _RUN_MIN, Note, _frac, _load

_OCTAVE: int = 12
_PPQ: int = 480                          # every file of the slice; `_ROLL_GAP` is read at it
_ROLL_GAP: Fraction = Fraction(20, 4 * _PPQ)  # 20 ticks: the stagger of every roll the MIDI spells
_REST: Fraction = Fraction(1, 32)        # the surface silent this long before a strike: after a rest
_APPROACH: Fraction = Fraction(1, 2)     # a strike this share of a bar before an arrival approaches it
_PEDAL_BARS: int = 1                     # a lowest pitch kept this many bars is a pedal
_THEME_CONF: float = 0.5                 # tTheme rows read as entries (0.5 and 0.85; 0.4 are episodes)
_ENTRY_ROLES: frozenset[str] = frozenset({"subject", "answer", "head"})
_KINDS: tuple[str, ...] = ("FREE", "IMIT", "ADAGIO", "FUGUE", "CLOSE", "CONCERTO", "912/1", "912/2")
# 912's stored movements (S1: 111 bars of the work), each its own row, never pooled into a kind.
_EXTRA: tuple[tuple[str, int, int, int, str], ...] = (("912", 1, 1, 67, "912/1"), ("912", 2, 1, 44, "912/2"))
_PRIORITY: tuple[str, ...] = ("END", "START", "ARRIVAL", "APPROACH", "LANDING", "UNDER", "PEDAL", "CHAIN", "BODY",
                             "ISOLATED")
_CADENTIAL: frozenset[str] = frozenset({"END", "ARRIVAL", "APPROACH"})
_HARMONY_SQL: str = ("SELECT onset, span, local_key, root_pc, quality, inversion, function FROM tHarmony "
                     "WHERE movement = ? ORDER BY onset")
_CADENCE_SQL: str = "SELECT onset, bar, type, key FROM tCadence WHERE movement = ? ORDER BY onset"
_THEME_SQL: str = ("SELECT off_lo, off_hi, role, actuator FROM tTheme WHERE movement = ? AND (confidence >= ? "
                   "OR role = 'episode') ORDER BY off_lo")
_PPQ_SQL: str = ("SELECT count(*) FROM vMovement v JOIN tMovement m ON m.ID = v.ID JOIN tFile f ON f.ID = m.file "
                 "WHERE v.catalog_number BETWEEN '910' AND '916' AND f.ppq <> ?")


@dataclass(frozen=True)
class Harm:
    on: Fraction
    off: Fraction
    key: str
    tonic: int
    root: int
    quality: str
    inversion: int
    function: str


@dataclass(frozen=True)
class Strike:
    """One moment of attack on the merged surface; a roll's notes gathered (`rolled`)."""
    on: Fraction
    notes: tuple[Note, ...]
    rolled: bool

    @property
    def pitches(self) -> tuple[int, ...]:
        return tuple(sorted({n.pitch for n in self.notes}))

    @property
    def size(self) -> int:
        return len(self.pitches)


@dataclass(frozen=True)
class Movement:
    label: str
    mid: int
    section: Section
    notes: tuple[Note, ...]              # by onset
    ons: tuple[Fraction, ...]            # the notes' onsets, for bisection
    reach: tuple[Fraction, ...]          # the latest release among notes[:i + 1]
    longest: Fraction
    strikes: tuple[Strike, ...]
    harmony: tuple[Harm, ...]
    cadences: tuple[tuple[Fraction, int, str, str], ...]
    themes: tuple[tuple[Fraction, Fraction, str, int | None], ...]

    @property
    def bar_len(self) -> Fraction:
        return self.section.bar_len

    @property
    def beat(self) -> Fraction:
        return self.section.bar_len / self.section.num


@dataclass(frozen=True)
class Reading:
    """One strike, read: what the summary tables count."""
    label: str
    kind: str
    index: int                           # in the movement's strikes
    strike: Strike
    bar: int
    pos: Fraction                        # in the bar, whole notes
    metric: str
    after_rest: bool
    anacrusis: bool
    chain: int                           # the length of the chain it sits in (1: isolated)
    harm: Harm | None
    tags: frozenset[str]
    function: str
    region: str                          # a fugue's: FINAL, EXPOSITION, ENTRY, EPISODE, OTHER; else '-'


def _gather(notes: tuple[Note, ...]) -> tuple[Strike, ...]:
    """The merged surface's strikes: exact onsets merged, a roll (`_ROLL_GAP`, all still sounding) gathered."""
    by_on: dict[Fraction, list[Note]] = defaultdict(list)
    for n in notes:
        by_on[n.on].append(n)
    ons = sorted(by_on)
    out: list[Strike] = []
    i = 0
    while i < len(ons):
        j = i
        while j + 1 < len(ons) and ons[j + 1] - ons[j] <= _ROLL_GAP:
            j += 1
        group = [n for on in ons[i:j + 1] for n in by_on[on]]
        if j > i and all(n.off > ons[j] for n in group):
            out.append(Strike(ons[i], tuple(group), True))
            i = j + 1
            continue
        out.append(Strike(ons[i], tuple(by_on[ons[i]]), False))
        i += 1
    return tuple(out)


def _movement(db: sqlite3.Connection, bwv: str, ordinal: int) -> Movement:
    mid, last = db.execute("SELECT v.ID, max(n.bar) FROM vMovement v JOIN vNoteStrict n ON n.movement = v.ID "
                           "WHERE v.catalog_number = ? AND v.ordinal = ?", (bwv, ordinal)).fetchone()
    assert mid is not None, f"BWV {bwv} has no preferred movement {ordinal}"
    whole = _load(db, bwv, ordinal, 1, last, "")
    notes = tuple(sorted(whole.notes, key=lambda n: (n.on, n.pitch)))
    reach: list[Fraction] = []
    for n in notes:
        reach.append(max(n.off, reach[-1]) if reach else n.off)
    harmony = []
    for o, s, k, r, q, inv, f in db.execute(_HARMONY_SQL, (mid,)):
        tonic = _tonic(k)
        assert tonic is not None, f"{bwv}/{ordinal}: tHarmony local key {k!r} unread"
        harmony.append(Harm(_frac(o), _frac(o) + _frac(s), k, tonic, int(r), q, int(inv), f))
    return Movement(f"{bwv}/{ordinal}", mid, whole.section, notes, tuple(n.on for n in notes), tuple(reach),
                    max(n.off - n.on for n in notes), _gather(notes), tuple(harmony),
                    tuple((_frac(o), b, t, k) for o, b, t, k in db.execute(_CADENCE_SQL, (mid,))),
                    tuple((_frac(lo), _frac(hi), r, a) for lo, hi, r, a in db.execute(_THEME_SQL, (mid, _THEME_CONF))))


def _sounding(m: Movement, t: Fraction) -> list[Note]:
    lo, hi = bisect_left(m.ons, t - m.longest), bisect_right(m.ons, t)
    return sorted((n for n in m.notes[lo:hi] if n.off > t), key=lambda n: n.pitch)


def _harm(m: Movement, t: Fraction) -> Harm | None:
    i = bisect_right([h.on for h in m.harmony], t) - 1
    return m.harmony[i] if i >= 0 and m.harmony[i].on <= t < m.harmony[i].off else None


def _metric(m: Movement, pos: Fraction) -> str:
    if pos == 0:
        return "downbeat"
    if (m.section.num, m.section.den) == (4, 4) and pos == m.bar_len / 2:
        return "half-bar"
    if pos % m.beat == 0:
        return "beat"
    return "half-beat" if pos % (m.beat / 2) == 0 else "finer"


def _bar_of(m: Movement, t: Fraction) -> int:
    return m.section.bar_lo + int((t - m.section.start) // m.bar_len)


def _fast(m: Movement, i: int) -> bool:
    """Whether strike *i* is a run note: one note attacked, the next strike at most `_RUN_IOI` later."""
    s = m.strikes
    return s[i].size == 1 and i + 1 < len(s) and s[i + 1].on - s[i].on <= _RUN_IOI


def _run_before(m: Movement, i: int) -> int:
    k = i - 1
    while k >= 0 and _fast(m, k):
        k -= 1
    return i - 1 - k


def _run_after(m: Movement, i: int) -> int:
    k = i + 1
    while k < len(m.strikes) and _fast(m, k):
        k += 1
    return k - i - 1


def _under(m: Movement, i: int) -> bool:
    if i + 1 >= len(m.strikes) or m.strikes[i + 1].on - m.strikes[i].on > m.beat:
        return False
    nxt = m.strikes[i + 1].on
    held = sum(1 for n in m.strikes[i].notes if n.off > nxt)
    return held >= 2 and _run_after(m, i) >= _RUN_MIN


def _pedal(m: Movement, i: int, lows: list[int | None]) -> bool:
    """Whether the strike's bass is the lowest sounding pitch at every strike of two notes or more through a stretch
    of `_PEDAL_BARS` bars or more. A single-note attack (a run over the pedal) is passed over: the MIDI gates a
    re-struck pedal short, so the run can sound below nothing between its strikes (913/1 b8-11)."""
    low = lows[i]
    assert low is not None, f"{m.label}: strike {i} sounds nothing"

    def keeps(k: int) -> bool:   # the pedal sounds below it, or it is a single attack above the pedal
        s = m.strikes[k]
        return lows[k] == low or (s.size == 1 and s.pitches[0] > low)

    lo, k = i, i - 1
    while k >= 0 and keeps(k):
        lo = k if lows[k] == low else lo
        k -= 1
    hi, k = i, i + 1
    while k < len(lows) and keeps(k):
        hi = k if lows[k] == low else hi
        k += 1
    end = max(n.off for n in m.strikes[hi].notes)
    return end - m.strikes[lo].on >= _PEDAL_BARS * m.bar_len


def exposition_end(m: Movement, lo: int, hi: int) -> int:
    """The bar the fugue's last part enters: the first bar attacking as many actuators as the fugue's median bar does.
    (`tTheme` cannot say: it lists head restatements, a part's first entry beside its own sequential repeats.)"""
    parts: dict[int, set[int]] = defaultdict(set)
    for n in m.notes:
        if lo <= n.bar <= hi:
            parts[n.bar].add(n.part)
    counts = sorted(len(parts[b]) for b in range(lo, hi + 1))
    return next(b for b in range(lo, hi + 1) if len(parts[b]) >= counts[len(counts) // 2])


def _region(m: Movement, s: Strike, bar: int, expo: int, lo_bar: int, hi: int) -> str:
    if bar > hi - _CLOSE_BARS:
        return "FINAL"
    if bar <= expo:
        return "EXPOSITION"
    entries = [(a, b, act) for a, b, r, act in m.themes if r in _ENTRY_ROLES and lo_bar <= _bar_of(m, a) <= hi]
    if any(a <= s.on < b for a, b, _act in entries):
        return "ENTRY"
    if any(a <= s.on < b for a, b, r, _act in m.themes if r == "episode"):
        return "EPISODE"
    return "OTHER"


def read_section(m: Movement, label: str, kind: str, lo: int, hi: int) -> list[Reading]:
    lows = [None if not (st := _sounding(m, s.on)) else st[0].pitch for s in m.strikes]
    arrivals = [o for o, _b, _t, _k in m.cadences]
    per_bar = Counter(s.notes[0].bar for s in m.strikes if s.size >= _CHORD_MIN)
    expo = exposition_end(m, lo, hi) if kind == "FUGUE" else 0
    out: list[Reading] = []
    for i, s in enumerate(m.strikes):
        bar = s.notes[0].bar
        if not lo <= bar <= hi or s.size < 2:
            continue
        pos = s.on - m.section.bar_start(bar)
        j = bisect_left(m.ons, s.on)
        after_rest = j == 0 or m.reach[j - 1] <= s.on - _REST
        chord = s.size >= _CHORD_MIN
        prev_chord = i > 0 and m.strikes[i - 1].size >= _CHORD_MIN
        next_chord = i + 1 < len(m.strikes) and m.strikes[i + 1].size >= _CHORD_MIN
        chain = 1
        if chord:
            a, b = i, i
            while a > 0 and m.strikes[a - 1].size >= _CHORD_MIN:
                a -= 1
            while b + 1 < len(m.strikes) and m.strikes[b + 1].size >= _CHORD_MIN:
                b += 1
            chain = b - a + 1
        nxt = next((t for t in m.strikes[i + 1:] if t.size >= _CHORD_MIN), None)
        anacrusis = (pos != 0 and pos >= m.bar_len - m.beat and nxt is not None
                     and nxt.on == m.section.bar_start(bar + 1) if bar < m.section.bar_hi else False)
        tags = set()
        if bar > hi - _CLOSE_BARS:
            tags.add("END")
        if bar == lo:
            tags.add("START")
        if any(o == s.on for o in arrivals):
            tags.add("ARRIVAL")
        if any(0 < o - s.on <= _APPROACH * m.bar_len for o in arrivals):
            tags.add("APPROACH")
        if _run_before(m, i) >= _RUN_MIN:
            tags.add("LANDING")
        if _under(m, i):
            tags.add("UNDER")
        if _pedal(m, i, lows):
            tags.add("PEDAL")
        if chord and (prev_chord or next_chord):
            tags.add("CHAIN")
        if chord and per_bar[bar] >= _CHORDAL_STRUCK:
            tags.add("BODY")
        function = next((t for t in _PRIORITY if t in tags), "ISOLATED")
        region = _region(m, s, bar, expo, lo, hi) if kind == "FUGUE" else "-"
        out.append(Reading(label, kind, i, s, bar, pos,
                           _metric(m, pos), after_rest, anacrusis, chain, _harm(m, s.on), frozenset(tags), function,
                           region))
    return out


def _all(db: sqlite3.Connection) -> tuple[list[tuple[str, str, Movement, int, int]], list[Reading]]:
    cache: dict[tuple[str, int], Movement] = {}
    rows: list[tuple[str, str, Movement, int, int]] = []
    readings: list[Reading] = []
    for bwv, ordinal, lo, hi, kind in SECTIONS + _EXTRA:
        m = cache.setdefault((bwv, ordinal), _movement(db, bwv, ordinal))
        label = f"{bwv}/{ordinal}" + ("" if lo == 1 else f":{lo}")
        rows.append((label, kind, m, lo, hi))
        readings += read_section(m, label, kind, lo, hi)
    return rows, readings


def _share(n: int, d: int) -> str:
    return f"{n}/{d} ({n / d:.2f})" if d else "0/0"


def _top(c: Counter, k: int = 4) -> str:
    total = sum(c.values())
    return " ".join(f"{key}:{v}" for key, v in c.most_common(k)) + (f" (of {total})" if total else "")


def _deg(h: Harm | None, pitch: int) -> str:
    return "?" if h is None else _DEGREE[(pitch - h.tonic) % _OCTAVE]


def _split(p: tuple[int, ...]) -> str:
    """'L+R' at the widest neighbour gap when it is an octave or more; 'no 8ve gap' otherwise."""
    gaps = [p[k + 1] - p[k] for k in range(len(p) - 1)]
    k = max(range(len(gaps)), key=lambda x: gaps[x])
    return f"{k + 1}+{len(p) - k - 1}" if gaps[k] >= _OCTAVE else "no 8ve gap"


def _doubled(r: Reading) -> list[str]:
    pcs = Counter(p % _OCTAVE for p in r.strike.pitches)   # distinct pitches: an octave doubling, never a unison
    h = r.harm
    return [("unread" if h is None else _MEMBER.get((pc - h.root) % _OCTAVE, "other")) for pc, c in pcs.items() if c > 1]


def _gate(m: Movement, r: Reading) -> Fraction:
    gates = sorted(n.off - r.strike.on for n in r.strike.notes)
    return gates[len(gates) // 2] / m.beat


def _where(rows: list[tuple[str, str, Movement, int, int]], readings: list[Reading]) -> None:
    print("== WHERE: strikes per bar (3+ chords, 2 double stops), per section")
    per: dict[str, Counter] = defaultdict(Counter)
    for label, kind, m, lo, hi in rows:
        mine = [r for r in readings if r.label == label]
        events = sum(1 for s in m.strikes if lo <= s.notes[0].bar <= hi)
        chords = sum(1 for r in mine if r.strike.size >= _CHORD_MIN)
        doubles = sum(1 for r in mine if r.strike.size == 2)
        big = sum(1 for r in mine if r.strike.size >= 4)
        bars = hi - lo + 1
        per[kind].update({"bars": bars, "events": events, "chords": chords, "doubles": doubles, "big": big,
                          "sections": 1})
        last = [s for s in m.strikes if lo <= s.notes[0].bar <= hi][-1]
        held = max(n.off for n in last.notes) - last.on
        print(f"  {label:9s} {kind:8s} bars {bars:3d} strikes {events:5d}  chords {chords:4d} ({chords / bars:.2f}/bar, "
              f"{chords / events:.2f} of strikes; 4+ {big:3d})  doubles {doubles:4d} ({doubles / bars:.2f}/bar)  "
              f"last strike {last.size}{' ROLL' if last.rolled else ''} held {held / m.beat} beats")
    print("  -- per kind")
    for kind in _KINDS:
        c = per[kind]
        print(f"  {kind:8s} sections {c['sections']} bars {c['bars']:4d}  chords {c['chords']:4d} "
              f"({c['chords'] / c['bars']:.2f}/bar, {c['chords'] / c['events']:.2f} of strikes; 4+ {c['big']} = "
              f"{c['big'] / c['bars']:.2f}/bar)  doubles {c['doubles']} ({c['doubles'] / c['bars']:.2f}/bar)")


def _when(readings: list[Reading], m_of: dict[str, Movement]) -> None:
    print("== WHEN (struck chords)")
    for kind in _KINDS:
        rs = [r for r in readings if r.kind == kind and r.strike.size >= _CHORD_MIN]
        if not rs:
            print(f"  {kind:8s} none")
            continue
        metric = Counter(r.metric for r in rs)
        chains = Counter(min(r.chain, 6) for r in rs)
        iois: Counter = Counter()
        for r in rs:
            m = m_of[r.label]
            if r.chain > 1 and r.index + 1 < len(m.strikes) and m.strikes[r.index + 1].size >= _CHORD_MIN:
                iois[str((m.strikes[r.index + 1].on - r.strike.on) / m.beat)] += 1
        print(f"  {kind:8s} n {len(rs)}  metric {_top(metric, 5)}")
        print(f"           after a rest {_share(sum(r.after_rest for r in rs), len(rs))}  anacrusis "
              f"{_share(sum(r.anacrusis for r in rs), len(rs))}  isolated {_share(chains[1], len(rs))}")
        print(f"           chain length (strikes in chains of n, 6 = 6+) {dict(sorted(chains.items()))}; "
              f"in-chain IOI in beats {_top(iois, 5)}")


def _how(readings: list[Reading], m_of: dict[str, Movement]) -> None:
    print("== HOW (struck chords)")
    for kind in _KINDS:
        rs = [r for r in readings if r.kind == kind and r.strike.size >= _CHORD_MIN]
        if not rs:
            continue
        sizes = Counter(min(r.strike.size, 6) for r in rs)
        spans = sorted(r.strike.pitches[-1] - r.strike.pitches[0] for r in rs)
        split = Counter(_split(r.strike.pitches) for r in rs)
        doubled = [r for r in rs if _doubled(r)]
        member = Counter(x for r in rs for x in _doubled(r))
        spacing = Counter("close" if r.strike.pitches[-1] - r.strike.pitches[1] <= _OCTAVE else "open" for r in rs)
        tops = Counter(_deg(r.harm, r.strike.pitches[-1]) for r in rs)
        bass = Counter(_deg(r.harm, r.strike.pitches[0]) for r in rs)
        gates = sorted(_gate(m_of[r.label], r) for r in rs)
        rolled = [r for r in rs if r.strike.rolled]
        n = len(rs)
        print(f"  {kind:8s} n {n}  sizes {dict(sorted(sizes.items()))} (6 = 6+)  span median {spans[n // 2]} "
              f"max {spans[-1]}")
        print(f"           split {_top(split, 5)}")
        print(f"           doubled {_share(len(doubled), n)} member {_top(member, 5)}  spacing {_top(spacing)}")
        print(f"           top degree {_top(tops, 5)}  bass degree {_top(bass, 5)}")
        print(f"           gate in beats: median {gates[n // 2]} quartiles {gates[n // 4]}-{gates[3 * n // 4]}  "
              f"rolled {len(rolled)} {[f'{r.label} b{r.bar} ({r.strike.size})' for r in rolled]}")


def _why(readings: list[Reading]) -> None:
    print("== WHY (struck chords): tHarmony at the strike, then tags and functions")
    for kind in _KINDS:
        rs = [r for r in readings if r.kind == kind and r.strike.size >= _CHORD_MIN]
        if not rs:
            continue
        roots = Counter("?" if r.harm is None else f"{_DEGREE[(r.harm.root - r.harm.tonic) % _OCTAVE]}"
                        f"{r.harm.quality}" for r in rs)
        inv = Counter("?" if r.harm is None else r.harm.inversion for r in rs)
        fn = Counter("?" if r.harm is None else r.harm.function for r in rs)
        tags = Counter(t for r in rs for t in r.tags)
        funcs = Counter(r.function for r in rs)
        print(f"  {kind:8s} n {len(rs)}  harmony {_top(roots, 6)}")
        print(f"           inversion {_top(inv)}  function {_top(fn, 5)}")
        print(f"           tags {dict(tags.most_common())}")
        print(f"           FUNCTION {' '.join(f'{f}:{funcs[f]}' for f in _PRIORITY if funcs[f])}")


def _cadences_struck(rows: list[tuple[str, str, Movement, int, int]]) -> None:
    print("== every tCadence arrival: what is attacked at its onset (3+ / 2 / 1 / nothing)")
    per: dict[str, Counter] = defaultdict(Counter)
    for label, kind, m, lo, hi in rows:
        on = {s.on: s.size for s in m.strikes}
        for o, b, t, _k in m.cadences:
            if lo <= b <= hi:
                size = on.get(o, 0)
                per[kind]["3+" if size >= _CHORD_MIN else str(size)] += 1
                per[kind][f"{t}:{'3+' if size >= _CHORD_MIN else size}"] += 1
    for kind in _KINDS:
        c = per[kind]
        total = c["3+"] + c["2"] + c["1"] + c["0"]
        print(f"  {kind:8s} arrivals {total}: struck {c['3+']} double {c['2']} single {c['1']} none {c['0']}  "
              f"{' '.join(f'{k}:{v}' for k, v in sorted(c.items()) if ':' in k)}")


def _runs_land(rows: list[tuple[str, str, Movement, int, int]]) -> None:
    print(f"== every run ({_RUN_MIN}+ single attacks at <= {_RUN_IOI}): what it lands on, and by step into it?")
    for kind in _KINDS:
        c: Counter = Counter()
        for label, k, m, lo, hi in rows:
            if k != kind:
                continue
            i = 0
            while i < len(m.strikes):
                j = i
                while j < len(m.strikes) and _fast(m, j):
                    j += 1
                if j - i >= _RUN_MIN and j < len(m.strikes) and lo <= m.strikes[j].notes[0].bar <= hi:
                    land = m.strikes[j]
                    size = "3+" if land.size >= _CHORD_MIN else str(land.size)
                    last = m.strikes[j - 1].pitches[0]
                    step = any(0 < abs(p - last) <= 2 for p in land.pitches)
                    c[size] += 1
                    c[f"{size} by step"] += step
                i = max(j, i + 1)
        total = c["1"] + c["2"] + c["3+"]
        print(f"  {kind:8s} runs {total}: onto a chord {c['3+']} (by step {c['3+ by step']}), a double stop {c['2']}, "
              f"a single note {c['1']}")


def laid(m: Movement, lo: int, hi: int) -> list[tuple[int, int, Fraction]]:
    """Every LAID chord of bars lo..hi: `_CHORD_MIN` or more single attacks in a row, each at most `_RUN_IOI` after
    the one before and every one still sounding at the next -- a chord written out as a held arpeggio (914's last
    bar), slower than a roll. As (bar, notes, the stagger in whole notes)."""
    out: list[tuple[int, int, Fraction]] = []
    s = m.strikes
    i = 0
    while i < len(s):
        j = i
        while (j + 1 < len(s) and s[j + 1].size == 1 and s[i].size == 1 and s[j + 1].on - s[j].on <= _RUN_IOI
               and all(n.off > s[j + 1].on for k in range(i, j + 1) for n in s[k].notes)):
            j += 1
        if j - i + 1 >= _CHORD_MIN and lo <= s[i].notes[0].bar <= hi:
            out.append((s[i].notes[0].bar, j - i + 1, s[i + 1].on - s[i].on))
        i = j + 1
    return out


def _laid_report(rows: list[tuple[str, str, Movement, int, int]]) -> None:
    print(f"== LAID chords ({_CHORD_MIN}+ single attacks at <= {_RUN_IOI}, all held): label bar(notes, stagger)")
    for kind in _KINDS:
        found = [f"{label} b{b}({n},{gap})" for label, k, m, lo, hi in rows if k == kind for b, n, gap in laid(m, lo, hi)]
        print(f"  {kind:8s} {len(found)}: {' '.join(found)}")


def summary(db: sqlite3.Connection) -> None:
    rows, readings = _all(db)
    m_of = {label: m for label, _k, m, _lo, _hi in rows}
    _where(rows, readings)
    _when(readings, m_of)
    _how(readings, m_of)
    _why(readings)
    _cadences_struck(rows)
    _runs_land(rows)
    _laid_report(rows)
    doubles = [r for r in readings if r.strike.size == 2]
    print("== DOUBLE STOPS: function per kind")
    for kind in _KINDS:
        funcs = Counter(r.function for r in doubles if r.kind == kind)
        metric = Counter(r.metric for r in doubles if r.kind == kind)
        print(f"  {kind:8s} n {sum(funcs.values())}  {' '.join(f'{f}:{funcs[f]}' for f in _PRIORITY if funcs[f])}  "
              f"metric {_top(metric, 5)}")


def _bars(rs: list[Reading]) -> str:
    """The bars holding *rs*, as ranges ('b61-80 b82-86')."""
    spans: list[list[int]] = []
    for b in sorted({r.bar for r in rs}):
        if spans and spans[-1][1] + 1 == b:
            spans[-1][1] = b
            continue
        spans.append([b, b])
    return " ".join(f"b{a}" if a == b else f"b{a}-{b}" for a, b in spans) or "-"


def _thick(r: Reading) -> bool:
    return any(c > 1 for c in Counter(n.part for n in r.strike.notes).values())


def fugue(db: sqlite3.Connection) -> None:
    _fugue_report(*_all(db))


def _ours(note: Path, trace: Path) -> Movement:
    """One of OUR fugues as a Movement: its notes (`note_movement`, each track a part), and in place of `tCadence`
    and `tTheme` the PLAN's cadences (arriving on their bar's downbeat), entries (a subject's bar, our subjects being
    one bar long) and episodes (`note_plan`). No `tHarmony`: our strikes read no chord (`_harm` None)."""
    rows = note_movement.read_rows(note)
    bars: int = rows[-1].bar
    notes = tuple(Note(i, r.on, r.on + r.value, r.midi, r.bar, r.track) for i, r in enumerate(rows))
    section = Section(0, 1, bars, 4, 4, Fraction(0), ())
    reach: list[Fraction] = []
    for n in notes:
        reach.append(max(n.off, reach[-1]) if reach else n.off)
    plan = note_plan.read_plan(trace)
    themes = tuple(sorted([(section.bar_start(e.bar), section.bar_start(e.bar + 1), "subject", e.voice)
                           for e in plan.entries]
                          + [(section.bar_start(p.lo), section.bar_start(p.hi + 1), "episode", None)
                             for p in plan.episodes]))
    return Movement(note.name, 0, section, notes, tuple(n.on for n in notes), tuple(reach),
                    max(n.off - n.on for n in notes), _gather(notes), (),
                    tuple((section.bar_start(c.bar), c.bar, c.kind, c.key) for c in plan.cadences), themes)


def ours(notes: list[Path], traces: list[Path]) -> None:
    """`fugue`'s report over OUR fugues (`_ours`)."""
    rows = [(m.label, "FUGUE", m, 1, m.section.bar_hi) for m in (_ours(n, t) for n, t in zip(notes, traces))]
    _fugue_report(rows, [r for label, kind, m, lo, hi in rows for r in read_section(m, label, kind, lo, hi)])


def _fugue_report(rows: list[tuple[str, str, Movement, int, int]], readings: list[Reading]) -> None:
    print("== FUGUE: where its struck chords fall, and are they only cadential (END, ARRIVAL, APPROACH)?")
    totals: Counter = Counter()
    for label, kind, m, lo, hi in rows:
        if kind != "FUGUE":
            continue
        rs = [r for r in readings if r.label == label and r.strike.size >= _CHORD_MIN]
        region = Counter(r.region for r in rs)
        funcs = Counter(r.function for r in rs)
        big = [r for r in rs if r.strike.size >= 4]
        thick = [r for r in rs if _thick(r)]
        cad = [r for r in rs if r.tags & _CADENTIAL]
        big_cad = [r for r in big if r.tags & _CADENTIAL]
        thick_cad = [r for r in thick if r.tags & _CADENTIAL]
        totals.update({"all": len(rs), "cad": len(cad), "big": len(big), "big_cad": len(big_cad),
                       "thick": len(thick), "thick_cad": len(thick_cad), "fugues": 1,
                       "with_big": int(bool(big)), "with_thick": int(bool(thick)),
                       "big_only_cad": int(bool(big) and len(big) == len(big_cad)),
                       "thick_only_cad": int(bool(thick) and len(thick) == len(thick_cad))})
        print(f"  {label:9s} bars {hi - lo + 1:3d} (exposition to b{exposition_end(m, lo, hi)}) chords {len(rs):4d} "
              f"({len(rs) / (hi - lo + 1):.2f}/bar)  regions {dict(region)}")
        print(f"            cadential {_share(len(cad), len(rs))}  functions "
              f"{' '.join(f'{f}:{funcs[f]}' for f in _PRIORITY if funcs[f])}")
        print(f"            4+ notes {len(big)}, cadential {len(big_cad)}, by region "
              f"{dict(Counter(r.region for r in big))}; elsewhere in {_bars([r for r in big if not r.tags & _CADENTIAL])}")
        print(f"            THICK {len(thick)}, cadential {len(thick_cad)}, by region "
              f"{dict(Counter(r.region for r in thick))}; elsewhere in "
              f"{_bars([r for r in thick if not r.tags & _CADENTIAL])}")
    t = totals
    print(f"  ALL: chords {t['all']}, cadential {_share(t['cad'], t['all'])}; 4+ {t['big']}, cadential "
          f"{_share(t['big_cad'], t['big'])}; THICK {t['thick']}, cadential {_share(t['thick_cad'], t['thick'])}")
    print(f"  fugues striking 4+ {t['with_big']}/{t['fugues']}, of them all cadential {t['big_only_cad']}/"
          f"{t['with_big']}; striking THICK {t['with_thick']}/{t['fugues']}, all cadential {t['thick_only_cad']}/"
          f"{t['with_thick']}")


def strikes(db: sqlite3.Connection, section: str) -> None:
    rows, readings = _all(db)
    labels = [label for label, *_rest in rows]
    assert section in labels, f"--section {section!r} is not a section; one of {labels}"
    m = next(m for label, _k, m, _lo, _hi in rows if label == section)
    for r in readings:
        if r.label != section:
            continue
        h = r.harm
        harm = "?" if h is None else (f"{_DEGREE[(h.root - h.tonic) % _OCTAVE]}{h.quality}/{h.inversion} {h.function} "
                                      f"@{h.key}")
        print(f"  b{r.bar:<3d}+{str(r.pos):6s} {r.metric:9s} ({r.strike.size}){' ROLL' if r.strike.rolled else ''} "
              f"[{' '.join(pitch_name(p) for p in r.strike.pitches)}] gate {_gate(m, r)}b  {harm}  "
              f"{r.function} {sorted(r.tags)}{'' if r.region == '-' else ' ' + r.region}"
              f"{' rest' if r.after_rest else ''}{' anacrusis' if r.anacrusis else ''}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("report", choices=("summary", "fugue", "strikes", "ours"))
    parser.add_argument("--section", type=str, default="911/2", help="strikes: the section, e.g. 911/2 or 911/1:5")
    parser.add_argument("--db", type=Path, default=_DB, help="canonical.db to read (default: the main checkout's)")
    parser.add_argument("--note", type=Path, nargs="*", default=[], help="ours: OUR fugues' 4/4 .note files")
    parser.add_argument("--trace", type=Path, nargs="*", default=[], help="ours: their .trace files, in order")
    args = parser.parse_args()
    if args.report == "ours":
        assert args.note and len(args.note) == len(args.trace), "ours needs --note files and as many --trace files"
        ours(args.note, args.trace)
        return
    assert args.db.is_file(), f"canonical.db not found at {args.db}; the DBs live in the main checkout's corpus/"
    db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    (other,) = db.execute(_PPQ_SQL, (_PPQ,)).fetchone()
    assert other == 0, f"{other} toccata movement(s) are not at ppq {_PPQ}; `_ROLL_GAP` is read at it"
    if args.report == "summary":
        summary(db)
        return
    if args.report == "fugue":
        fugue(db)
        return
    strikes(db, args.section)


if __name__ == "__main__":
    main()
