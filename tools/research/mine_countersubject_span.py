# lawcheck: M008 an analysis/reporting CLI -- one small function per measure over the exposition
# windows plus the per-movement census that explains them, read as one report; cutting it at a
# statement count would separate the numbers from the windows they were measured over.

"""Measure the SPAN and VERTICAL PLACEMENT of Bach's countersubject lines through the first THREE
entries of an exposition (the register-neutral subject-generator design, 2026-09-17).

    python tools/research/mine_countersubject_span.py [--db corpus/canonical.db] [--out <path>]

The subject generator sweeps register-free invertible pairs and triples, yet nothing in it states
how wide a countersubject or a third line may range over one subject length, or how far apart the
lines of an exposition sit. This is that corpus fact, committed as data. Read-only on the DB
(`mode=ro`); deterministic (no RNG, exact Fraction time, sorted iteration); exit code 0 always --
this is a measurement, not a gate. Its `span_draw` section is READ LIVE by the counterpoint solver's
span law (`counterpoint.span_draw`).

POPULATIONS
  The preferred movements of BWV 772-786 (corpus genre invention: `inventions`), BWV 787-801
  (sinfonia: `sinfonias`) and BWV 846-893 (fugue: `fugues`, WTC I and II). 78 movements, junk
  notes excluded, no metre change -- all three asserted by the committed P1 reader this tool
  REUSES rather than copies: `analysis.device.extract_countersubject_io.read_movements` (the
  population query) and `extract_countersubject_streams.streams_of` / `metre_of` (time from the
  bar-1 downbeat in whole notes; sounding end = onset + Duration, or the release under a doubted
  Duration; pitch transposed by the key label to C major / A minor and spelled with sharps,
  diatonic position = octave * 7 + letter; beat = 3/den in a compound metre, else 1/den). The
  population a movement belongs to is read off the reader's label ('BWV <nnn> <genre>') and its
  catalogue range and corpus genre must agree.

TWO ENTRY DETECTORS
  Both locate entries 1-3 and then measure the SAME windows the same way (WINDOWS, LINES, VERTICAL
  PLACEMENT below). The FIRST-ONSET census is the top-level tables, kept unchanged for comparability;
  the IMITATION-LOCATED entries are `imitation_located`, and theirs are the windows `span_draw` pools.

ENTRIES AND WINDOWS (first-onset census)
  Actuators are ordered by first sounding onset (tie: lower MIDI ordinal): A = entry 1, B = entry
  2, C = entry 3. L = onset(B) - onset(A), the subject length.
  SUBJECT  = A's line over [onset(A), onset(B)).
  WINDOW 2 = [onset(B), onset(B) + L): ANSWER = B's line, CS1 = A's line.
  WINDOW 3 = [onset(C), onset(C) + L), movements of 3+ actuators only: ENTRY = C's line,
             CS1 = B's line (the voice that just stated the answer), CS2 = A's line (the third line).
  A window is SKIPPED, one reason each, counted per window, checked in this order: (w3 only) fewer
  than three actuators; L under one beat; then for each countersubject line in turn (w2: cs1; w3:
  cs1, then cs2): the line silent (no note of its actuator sounding) for more than half the
  window, then fewer than 3 distinct onsets of its actuator in the window. The entering line is
  not checked: it attacks at the window start by construction. Window 2 and window 3 are judged
  independently, so a movement may use one and skip the other.
  INTRUDER: an actuator outside the window's voices attacks inside the window -- the texture there is
  thicker than the window's voices. Under first-onset entries that is exactly a later entry (w2: C or
  later; w3: D or later) first sounding inside the window. Flagged, never filtered.
  IMITATIVE: the window's entering line literally imitates A's head -- the HEAD at an attack is the
  next 4 inter-onset intervals AND the next 4 move signs (+1/0/-1) of the reduced line, and the
  entering line's head at the window start equals A's head at A's entry (a line with fewer than 5
  notes from there has no head and is not imitative). Window 2 flags B, window 3 flags C. Every table
  is written for `all` windows and for the `imit` subset.

IMITATION-LOCATED ENTRIES (`imitation_located`)
  Every actuator reduced to its HIGHEST note per onset (`meta.head_chordal_onsets` counts where that
  had a choice to make, over whole streams). A STATEMENT of the leader's head H at an attack of
  another actuator: the attack lies a whole number of beats from the leader's first onset (the same
  place in the beat -- without it a running figure states a 4-move head almost anywhere: BWV 780
  bar 2, and a pickup note one IOI before the real entry passes as a relaxed statement: BWV 777),
  and its head there has H's move signs and H's inter-onset intervals, OR -- the one relaxation,
  for a shortened or lengthened first note (BWV 849) -- every interval but the first. `head: exact`
  / `head: relaxed` name which. No inversion and no sign change is accepted; `meta.lost` lists the
  movements whose entries would change were an inversion, one changed sign, or an unaligned
  statement also accepted.
  LEADER: actuators in first-onset order (tie: lower ordinal); the first X whose head at its first
  onset t1 is stated in another actuator at an onset in (t1, t1 + MAX_SEARCH], MAX_SEARCH = 4 bars.
  Entry 1 = X at t1. Entry 2 = the earliest such statement, actuator Y at t2 (tie: lower ordinal);
  L = t2 - t1. Entry 3 = the earliest statement of X's head in a third actuator Z (neither X nor Y)
  at an onset after t2, unbounded. WINDOW 2 = [t2, t2 + L): answer = Y, cs1 = X, subject = X over
  [t1, t2). WINDOW 3 = [t3, t3 + L): entry = Z, cs1 = Y, cs2 = X. Skips, in order: w2 -- no leader,
  L under one beat, then the cs1 checks; w3 -- fewer than three actuators, no leader, L under one
  beat, no third entry, then the cs1 and cs2 checks. IMITATIVE is the same exact test, so `imit`
  drops the relaxed statements. Every movement carries both detectors' entries side by side (actuator,
  1-based bar, offset in the bar in whole notes; bar 0 is an anacrusis) and whether they `agree`.

SPAN DRAW (`span_draw`, the solver's data contract)
  The pooled countersubject lines cs1_w2, cs1_w3 and cs2_w3, one per (movement, role), over the
  imitation-located windows of all three populations (`all`, relaxed statements included), in
  length classes (0, 1], (1, 2], (2, 4] bars of L -- MAX_SEARCH caps L, so every window lands in
  one. Each line is written RAW as [notes, span] (its attacks in the window, its diatonic span),
  sorted ascending, so the solver can condition a span on a note count; `n` = the class's lines.
  No window is filtered, corpus defects included. `adjacent_distance_max`: over the same windows (both), the per-window MAXIMUM upper-minus-lower
  semitone distance over every adjacent pair, its largest value (the first in BWV, window, top-pair
  order) with where it occurs, and the q50 / q90 of that per-window maximum.

LINES
  One note per onset. The window's voices are RANKED top to bottom by the median MIDI of every note
  each attacks in the window (tie: the earlier entry above). The top voice keeps its HIGHEST note
  per onset, the bottom voice its LOWEST, a middle voice (window 3 only) its highest. With two
  voices this is exactly the P1 rule (the side away from the other voice). A voice's reduction is
  made per window, so A reads differently in window 2 and window 3 only where it strikes a chord.
  `meta.chordal_onsets` counts where the reduction mattered.
  Per line, over its attacks in the window:
    span          max - min diatonic position (the sweep's line-span arithmetic: pitch levels
                  [0, 3, 0, -5, -11, -13] span 16)
    span_st       max - min MIDI
    notes         attacks
    leap          the largest move between consecutive attacks, in diatonic steps
    wide          moves of >= 6 diatonic steps (a seventh or wider)
    net           last position - first position, diatonic steps (negative = descends)
  Sharp spelling puts a flat-side tone on the letter below (B-flat reads A#), so a step count
  involving a chromatic tone may be one off; sizes only, never kind.
  span_per_bar  span / (L in bars). `le_1_bar` / `gt_1_bar` split every span table at L <= 1 bar.
  `over_N`      the share of windows whose span EXCEEDS N (the old sweep gate's comparator,
                `span > ceiling`); N = 8, 10, 13 and 16 -- the last two the sweep's
                `line_span_soft_target` / `line_span_safety_ceiling` when this census was first
                mined, frozen here since the span law retired both (2026-09-17).

VERTICAL PLACEMENT
  For each ADJACENT pair of ranked voices (upper, lower): at every attack of either reduced line in
  the window, the upper minus the lower sounding MIDI (a sample where either rests is dropped):
  `med` / `min` / `max` of that distance per window, `crossed` (distance < 0) and `unison` (0)
  sample counts, and `gap` = median(upper) - median(lower) of the rank medians above. Window 3 also
  carries the OUTER span: max - min over every attack of all three lines, in diatonic steps and
  semitones, and the rank ORDER (roles top to bottom) with the LOWEST role.
  ENTRY ORDER (first-onset census only): over the movement, each actuator's register rank by the
  median MIDI of all its notes (1 = highest; tie: lower ordinal); `bass_entry` = the entry position of
  the lowest actuator.

QUANTILES
  q05 ... q95 by linear interpolation between order statistics (Hyndman-Fan type 7). An empty
  selection is written `{n: 0}`.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sqlite3
import statistics
import subprocess
import sys
from bisect import bisect_left
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from analysis.device.countersubject_types import CsLine, CsMovementRow, CsNote, CsNoteRow
from analysis.device.extract_countersubject_io import read_movements
from analysis.device.extract_countersubject_streams import metre_of, streams_of
from analysis.io.corpus_provenance import stamp_of, to_json

_ROOT: Path = Path(__file__).resolve().parents[2]
_DEFAULT_DB: str = "corpus/canonical.db"
_DEFAULT_OUT: str = "data/mined/_corpus/countersubject_span.yaml"
# (population, corpus genre, first BWV, last BWV). `read_movements` selects exactly these 78.
_POPULATIONS: tuple[tuple[str, str, int, int], ...] = (
    ("inventions", "invention", 772, 786), ("sinfonias", "sinfonia", 787, 801),
    ("fugues", "fugue", 846, 893))
_POOLED: str = "pooled"
_SUBSETS: tuple[str, ...] = ("all", "imit")
_LENGTH_CLASSES: tuple[str, ...] = ("le_1_bar", "gt_1_bar")
_LABEL: re.Pattern[str] = re.compile(r"^BWV (\d{3}) ([a-z]+)$")
_MIN_ATTACKS: int = 3
_SILENT_SHARE_MAX: Fraction = Fraction(1, 2)
_HEAD_MOVES: int = 4
_WIDE_LEAP_STEPS: int = 6
_QUANTILES: tuple[int, ...] = (5, 25, 50, 75, 90, 95)
# over_N cuts: 8, 10, and the sweep's retired line-span soft target (13) and safety ceiling (16) as they
# stood when this census was first mined -- frozen so the census keeps its keys after the span law
# replaced both tunables (2026-09-17).
_SPAN_CUTS: tuple[int, ...] = (8, 10, 13, 16)
# (table name, window slot, role) -- every line table, in output order.
_LINE_TABLES: tuple[tuple[str, str, str], ...] = (
    ("subject", "w2", "subject"), ("answer_w2", "w2", "answer"), ("cs1_w2", "w2", "cs1"),
    ("entry_w3", "w3", "entry"), ("cs1_w3", "w3", "cs1"), ("cs2_w3", "w3", "cs2"))
_SKIP_VOICES: str = "fewer than three actuators"
_SKIP_SHORT: str = "L under one beat"
_SKIP_NO_LEADER: str = "no leader"
_SKIP_NO_THIRD: str = "no third entry"
_WINDOW_3_VOICES: int = 3
_IMITATION: str = "imitation_located"
# A leader's head is looked for this many bars past its first onset, which also caps L.
_MAX_SEARCH_BARS: int = 4
# span_draw's length classes: upper bounds in bars, each class (previous bound, bound].
_DRAW_CLASS_BARS: tuple[int, ...] = (1, 2, _MAX_SEARCH_BARS)
_DRAW_ROLES: tuple[str, ...] = ("cs1_w2", "cs1_w3", "cs2_w3")
_DRAW_QUANTILES: tuple[int, ...] = (50, 90)


@dataclass(frozen=True)
class Voice:
    """One entry's line inside one window, reduced to one note per onset by its rank there."""
    role: str
    ordinal: int
    line: CsLine
    median: float                # median MIDI of every note the actuator attacks in the window
    chordal: int                 # onsets in the window where the actuator attacks > 1 note


@dataclass(frozen=True)
class Shape:
    """A line's measures over its attacks in a window."""
    notes: int
    span: int                    # diatonic steps
    span_st: int                 # semitones
    leap: int                    # largest move, diatonic steps
    wide: int                    # moves >= _WIDE_LEAP_STEPS
    net: int                     # last - first, diatonic steps


@dataclass(frozen=True)
class Pair:
    """Two adjacent ranked voices sampled at every attack of either."""
    upper: str
    lower: str
    samples: int
    med: float
    low: int
    high: int
    crossed: int
    unison: int
    gap: float


@dataclass(frozen=True)
class Window:
    """One used window: voices top to bottom, each line's shape, the adjacent pairs."""
    voices: tuple[Voice, ...]
    shapes: dict[str, Shape]     # role -> shape; window 2 also carries 'subject'
    pairs: tuple[Pair, ...]      # top pair first
    imitative: bool
    intruder: bool
    outer_steps: int
    outer_st: int

    @property
    def order(self) -> str:
        return ">".join(v.role for v in self.voices)


@dataclass(frozen=True)
class Entry:
    """One located entry: its actuator, its onset, and how its head was found."""
    ordinal: int
    onset: Fraction
    head: str                    # 'first' (first-onset census); 'leader', 'exact', 'relaxed' (imitation)


@dataclass(frozen=True)
class Rule:
    """What counts as a statement of a leader's head. Only the census rule builds windows; the others
    only report what the census rule loses."""
    name: str
    relaxed_first: bool          # the first inter-onset interval may differ
    inverted: bool               # the move signs may all be negated
    one_sign: bool               # exactly one move sign may differ
    aligned: bool                # the statement sits where the leader sits within the beat


_CENSUS_RULE: Rule = Rule(name="census", relaxed_first=True, inverted=False, one_sign=False, aligned=True)
_LOSS_RULES: tuple[Rule, ...] = (
    Rule(name="inversion", relaxed_first=True, inverted=True, one_sign=False, aligned=True),
    Rule(name="one_sign_change", relaxed_first=True, inverted=False, one_sign=True, aligned=True),
    Rule(name="unaligned", relaxed_first=True, inverted=False, one_sign=False, aligned=False))

Head = tuple[tuple[Fraction, ...], tuple[int, ...]]


@dataclass(frozen=True)
class Piece:
    """One population movement as read: its metre, its streams and their reductions."""
    bwv: int
    population: str
    metre: tuple[int, int]
    beat: Fraction
    streams: dict[int, list[CsNote]]
    lines: dict[int, CsLine]     # each stream's highest note per onset
    order: tuple[int, ...]       # actuators by first sounding onset (tie: lower ordinal)

    @property
    def bar(self) -> Fraction:
        return Fraction(*self.metre)


@dataclass(frozen=True)
class Movement:
    """One population movement under one detector: its entries and both windows (a Window, or its
    skip reason)."""
    bwv: int
    population: str
    metre: tuple[int, int]
    length: Fraction             # L, whole notes (0 where no entries were located)
    beats: Fraction              # L in beats
    bars: Fraction               # L in bars
    located: tuple[Entry, ...]   # first-onset: every actuator; imitation: entries 1-3, or none
    ranks: tuple[int, ...]       # each entry's register rank over the movement, 1 = highest
    w2: Window | str
    w3: Window | str

    @property
    def entries(self) -> tuple[int, ...]:
        return tuple(e.ordinal for e in self.located)

    def window(self, slot: str) -> Window | str:
        return self.w2 if slot == "w2" else self.w3


# ------------------------------------------------------------------ extraction

def _population(label: str) -> tuple[int, str]:
    """(BWV number, population) from the reader's label, its range and genre cross-checked."""
    match = _LABEL.match(label)
    assert match is not None, (
        f"movement label {label!r} is not 'BWV <nnn> <genre>': read_movements changed its label")
    number: int = int(match.group(1))
    names: list[str] = [name for name, genre, lo, hi in _POPULATIONS
                        if genre == match.group(2) and lo <= number <= hi]
    assert len(names) == 1, (
        f"{label}: catalogue number and corpus genre name no single population of {_POPULATIONS}")
    return number, names[0]


def _covered(notes: list[CsNote], lo: Fraction, hi: Fraction) -> Fraction:
    """How long, within [lo, hi), at least one of `notes` sounds."""
    spans = sorted((max(n.onset, lo), min(n.end, hi)) for n in notes if n.end > lo and n.onset < hi)
    total: Fraction = Fraction(0)
    reach: Fraction = lo
    for start, stop in spans:
        total += max(stop - max(start, reach), Fraction(0))
        reach = max(reach, stop)
    return total


def _line_skip(notes: list[CsNote], *, role: str, lo: Fraction, hi: Fraction) -> str | None:
    """The skip reason for a countersubject line in [lo, hi), or None when it is usable."""
    if (hi - lo) - _covered(notes, lo, hi) > _SILENT_SHARE_MAX * (hi - lo):
        return f"{role} silent > half the window"
    if len({n.onset for n in notes if lo <= n.onset < hi}) < _MIN_ATTACKS:
        return f"fewer than {_MIN_ATTACKS} {role} attacks"
    return None


def _reduce(notes: list[CsNote], *, highest: bool) -> CsLine:
    """One note per onset over the whole stream, keeping a chord's highest or lowest note."""
    chosen: dict[Fraction, CsNote] = {}
    for n in notes:
        cur: CsNote | None = chosen.get(n.onset)
        if cur is None or (n.midi > cur.midi if highest else n.midi < cur.midi):
            chosen[n.onset] = n
    ordered: tuple[CsNote, ...] = tuple(chosen[t] for t in sorted(chosen))
    return CsLine(notes=ordered, onsets=tuple(n.onset for n in ordered))


def _shape(line: CsLine, lo: Fraction, hi: Fraction) -> Shape:
    attacks: tuple[CsNote, ...] = line.between(lo, hi)
    assert attacks, f"a measured line has no attack in [{lo}, {hi})"
    pos: list[int] = [n.pos for n in attacks]
    midi: list[int] = [n.midi for n in attacks]
    moves: list[int] = [abs(b - a) for a, b in zip(pos, pos[1:])]
    return Shape(notes=len(attacks), span=max(pos) - min(pos), span_st=max(midi) - min(midi),
                 leap=max(moves, default=0), wide=sum(1 for m in moves if m >= _WIDE_LEAP_STEPS),
                 net=pos[-1] - pos[0])


def _pair(upper: Voice, lower: Voice, lo: Fraction, hi: Fraction) -> Pair:
    times: list[Fraction] = sorted({n.onset for v in (upper, lower) for n in v.line.between(lo, hi)})
    distances: list[int] = []
    for t in times:
        u, d = upper.line.sounding(t), lower.line.sounding(t)
        if u is None or d is None:
            continue
        distances.append(u.midi - d.midi)
    assert distances, f"{upper.role}/{lower.role}: never sound together in [{lo}, {hi})"
    return Pair(upper=upper.role, lower=lower.role, samples=len(distances),
                med=float(statistics.median(distances)), low=min(distances), high=max(distances),
                crossed=sum(1 for x in distances if x < 0), unison=sum(1 for x in distances if x == 0),
                gap=upper.median - lower.median)


def _head(line: CsLine, index: int) -> Head | None:
    """The next _HEAD_MOVES inter-onset intervals and move signs from the line's `index`-th attack;
    None when fewer moves follow."""
    notes: tuple[CsNote, ...] = line.notes[index:index + _HEAD_MOVES + 1]
    if len(notes) <= _HEAD_MOVES:
        return None
    return (tuple(b.onset - a.onset for a, b in zip(notes, notes[1:])),
            tuple((b.midi > a.midi) - (b.midi < a.midi) for a, b in zip(notes, notes[1:])))


def _attack_index(line: CsLine, at: Fraction) -> int:
    i: int = bisect_left(line.onsets, at)
    assert i < len(line.onsets) and line.onsets[i] == at, (
        f"a head is read from an attack, and the line has none at {at}")
    return i


def _imitates(lead: CsLine, lead_at: Fraction, follow: CsLine, follow_at: Fraction) -> bool:
    """The follower's head at `follow_at` equals the leader's head at `lead_at` exactly."""
    head: Head | None = _head(lead, _attack_index(lead, lead_at))
    return head is not None and head == _head(follow, _attack_index(follow, follow_at))


def _voices(streams: dict[int, list[CsNote]], roles: tuple[tuple[str, int], ...],
            lo: Fraction, hi: Fraction) -> tuple[Voice, ...]:
    """The roles ranked top to bottom (tie: earlier entry above), each reduced by its rank."""
    medians: list[float] = [float(statistics.median(n.midi for n in streams[o] if lo <= n.onset < hi))
                            for _, o in roles]
    ranked: list[int] = sorted(range(len(roles)), key=lambda i: (-medians[i], i))
    out: list[Voice] = []
    for k, i in enumerate(ranked):
        role, ordinal = roles[i]
        chords: Counter[Fraction] = Counter(n.onset for n in streams[ordinal] if lo <= n.onset < hi)
        out.append(Voice(role=role, ordinal=ordinal, median=medians[i],
                         line=_reduce(streams[ordinal], highest=k < len(ranked) - 1),
                         chordal=sum(1 for c in chords.values() if c > 1)))
    return tuple(out)


def _window(streams: dict[int, list[CsNote]], *, roles: tuple[tuple[str, int], ...],
            checked: tuple[str, ...], lo: Fraction, hi: Fraction, lead_at: Fraction,
            subject_from: Fraction | None) -> Window | str:
    """A used window, or its skip reason. `roles` in entry order: roles[0] is the first entry (at
    `lead_at`), roles[-1] enters at `lo`."""
    by_role: dict[str, int] = dict(roles)
    for role in checked:
        reason: str | None = _line_skip(streams[by_role[role]], role=role, lo=lo, hi=hi)
        if reason is not None:
            return reason
    voices: tuple[Voice, ...] = _voices(streams, roles, lo, hi)
    of: dict[str, Voice] = {v.role: v for v in voices}
    shapes: dict[str, Shape] = {role: _shape(of[role].line, lo, hi) for role, _ in roles}
    if subject_from is not None:
        shapes = {"subject": _shape(of[roles[0][0]].line, subject_from, lo)} | shapes
    attacks: list[CsNote] = [n for v in voices for n in v.line.between(lo, hi)]
    others: list[int] = [o for o in streams if o not in by_role.values()]
    return Window(voices=voices, shapes=shapes,
                  pairs=tuple(_pair(u, d, lo, hi) for u, d in zip(voices, voices[1:])),
                  imitative=_imitates(of[roles[0][0]].line, lead_at, of[roles[-1][0]].line, lo),
                  intruder=any(lo <= n.onset < hi for o in others for n in streams[o]),
                  outer_steps=max(n.pos for n in attacks) - min(n.pos for n in attacks),
                  outer_st=max(n.midi for n in attacks) - min(n.midi for n in attacks))


def _ranks(streams: dict[int, list[CsNote]], order: tuple[int, ...]) -> tuple[int, ...]:
    """Each entry's register rank over the whole movement (1 = highest; tie: lower ordinal)."""
    medians: dict[int, float] = {o: float(statistics.median(n.midi for n in s)) for o, s in streams.items()}
    by_height: list[int] = sorted(streams, key=lambda o: (-medians[o], o))
    return tuple(by_height.index(o) + 1 for o in order)


def _piece(row: CsMovementRow, notes: list[CsNoteRow]) -> Piece:
    bwv, population = _population(row.label)
    metre, beat, _ = metre_of(row)
    streams: dict[int, list[CsNote]] = streams_of(row, notes)
    order: tuple[int, ...] = tuple(sorted(streams, key=lambda o: (streams[o][0].onset, o)))
    assert len(order) >= 2, f"{row.label}: fewer than two sounding actuators -- not a P1 movement"
    return Piece(bwv=bwv, population=population, metre=metre, beat=beat, streams=streams,
                 lines={o: _reduce(s, highest=True) for o, s in streams.items()}, order=order)


def _movement(p: Piece) -> Movement:
    """The first-onset census of one movement."""
    streams: dict[int, list[CsNote]] = p.streams
    order: tuple[int, ...] = p.order
    starts: tuple[Fraction, ...] = tuple(streams[o][0].onset for o in order)
    length: Fraction = starts[1] - starts[0]
    w2: Window | str = _SKIP_SHORT
    w3: Window | str = _SKIP_VOICES if len(order) < 3 else _SKIP_SHORT
    if length >= p.beat:
        w2 = _window(streams, roles=(("cs1", order[0]), ("answer", order[1])), checked=("cs1",),
                     lo=starts[1], hi=starts[1] + length, lead_at=starts[0], subject_from=starts[0])
    if length >= p.beat and len(order) >= 3:
        w3 = _window(streams, roles=(("cs2", order[0]), ("cs1", order[1]), ("entry", order[2])),
                     checked=("cs1", "cs2"), lo=starts[2], hi=starts[2] + length, lead_at=starts[0],
                     subject_from=None)
    return Movement(bwv=p.bwv, population=p.population, metre=p.metre, length=length,
                    beats=length / p.beat, bars=length / p.bar,
                    located=tuple(Entry(ordinal=o, onset=t, head="first") for o, t in zip(order, starts)),
                    ranks=_ranks(streams, order), w2=w2, w3=w3)


# ------------------------------------------------------------------ imitation-located entries

def _statement(head: Head, other: Head | None, rule: Rule) -> str | None:
    """How `other` states `head` under `rule` ('exact', 'relaxed', 'inverted', 'one_sign'), or None."""
    if other is None:
        return None
    rhythm: bool = other[0] == head[0] or (rule.relaxed_first and other[0][1:] == head[0][1:])
    if not rhythm:
        return None
    kind: str = "exact" if other[0] == head[0] else "relaxed"
    if other[1] == head[1]:
        return kind
    if rule.inverted and other[1] == tuple(-s for s in head[1]):
        return "inverted"
    if rule.one_sign and sum(1 for a, b in zip(head[1], other[1]) if a != b) == 1:
        return "one_sign"
    return None


def _earliest(p: Piece, heads: dict[int, list[Head | None]], head: Head, *, anchor: Fraction,
              exclude: tuple[int, ...], after: Fraction, until: Fraction | None, rule: Rule) -> Entry | None:
    """The earliest statement of `head` in an actuator outside `exclude`, at an onset in (after, until]
    (unbounded above when `until` is None) and, under an aligned rule, a whole number of beats from
    `anchor`, the leader's first onset; tie: lower ordinal."""
    found: list[Entry] = []
    for o in sorted(p.lines):
        if o in exclude:
            continue
        onsets: tuple[Fraction, ...] = p.lines[o].onsets
        for i in range(bisect_left(onsets, after), len(onsets)):
            if onsets[i] <= after or (rule.aligned and (onsets[i] - anchor) % p.beat != 0):
                continue
            if until is not None and onsets[i] > until:
                break
            kind: str | None = _statement(head, heads[o][i], rule)
            if kind is not None:
                found.append(Entry(ordinal=o, onset=onsets[i], head=kind))
                break
    return min(found, key=lambda e: (e.onset, e.ordinal), default=None)


def _locate(p: Piece, rule: Rule) -> tuple[Entry, ...]:
    """Entries 1-3 located by imitation of the leader's head; () when no actuator leads."""
    heads: dict[int, list[Head | None]] = {o: [_head(line, i) for i in range(len(line.notes))]
                                           for o, line in p.lines.items()}
    for x in p.order:
        head: Head | None = heads[x][0]
        if head is None:
            continue
        t1: Fraction = p.lines[x].onsets[0]
        second: Entry | None = _earliest(p, heads, head, anchor=t1, exclude=(x,), after=t1,
                                         until=t1 + _MAX_SEARCH_BARS * p.bar, rule=rule)
        if second is None:
            continue
        leader: Entry = Entry(ordinal=x, onset=t1, head="leader")
        third: Entry | None = _earliest(p, heads, head, anchor=t1, exclude=(x, second.ordinal),
                                        after=second.onset, until=None, rule=rule)
        return (leader, second) if third is None else (leader, second, third)
    return ()


def _imitation(p: Piece, located: tuple[Entry, ...]) -> Movement:
    """One movement's windows at its imitation-located entries."""
    few: bool = len(p.order) < _WINDOW_3_VOICES
    if not located:
        return Movement(bwv=p.bwv, population=p.population, metre=p.metre, length=Fraction(0),
                        beats=Fraction(0), bars=Fraction(0), located=(), ranks=(), w2=_SKIP_NO_LEADER,
                        w3=_SKIP_VOICES if few else _SKIP_NO_LEADER)
    x, y = located[0], located[1]
    length: Fraction = y.onset - x.onset
    w2: Window | str = _SKIP_SHORT
    w3: Window | str = _SKIP_VOICES if few else _SKIP_SHORT
    if length >= p.beat:
        w2 = _window(p.streams, roles=(("cs1", x.ordinal), ("answer", y.ordinal)), checked=("cs1",),
                     lo=y.onset, hi=y.onset + length, lead_at=x.onset, subject_from=x.onset)
    if length >= p.beat and not few:
        w3 = _SKIP_NO_THIRD
    if length >= p.beat and len(located) == _WINDOW_3_VOICES:
        z: Entry = located[2]
        w3 = _window(p.streams, roles=(("cs2", x.ordinal), ("cs1", y.ordinal), ("entry", z.ordinal)),
                     checked=("cs1", "cs2"), lo=z.onset, hi=z.onset + length, lead_at=x.onset,
                     subject_from=None)
    return Movement(bwv=p.bwv, population=p.population, metre=p.metre, length=length,
                    beats=length / p.beat, bars=length / p.bar, located=located,
                    ranks=_ranks(p.streams, tuple(e.ordinal for e in located)), w2=w2, w3=w3)


def _key(entries: tuple[Entry, ...]) -> tuple[tuple[int, Fraction], ...]:
    return tuple((e.ordinal, e.onset) for e in entries)


def _agree(first: Movement, imitation: Movement) -> bool:
    """Both detectors name the same actuators at the same onsets for the entries they locate."""
    return _key(first.located[:_WINDOW_3_VOICES]) == _key(imitation.located)


# ------------------------------------------------------------------ aggregation

def _fmt(v: float) -> str:
    return str(int(v)) if float(v).is_integer() else f"{v:.2f}"


def _share(k: int, n: int) -> str:
    return f"{k / n:.4f}"


def _quantile(ordered: list[float], q: int) -> float:
    h: float = (len(ordered) - 1) * q / 100
    i: int = math.floor(h)
    j: int = min(i + 1, len(ordered) - 1)
    return ordered[i] + (ordered[j] - ordered[i]) * (h - i)


def _summary(values: list[float], *, spans: bool = False) -> str:
    """A flow mapping: n, min, the quantiles, max, mean; for spans the over_N shares and histogram."""
    if not values:
        return "{n: 0}"
    ordered: list[float] = sorted(values)
    parts: list[str] = [f"n: {len(ordered)}", f"min: {_fmt(ordered[0])}"]
    parts += [f"q{q:02d}: {_fmt(_quantile(ordered, q))}" for q in _QUANTILES]
    parts += [f"max: {_fmt(ordered[-1])}", f"mean: {_fmt(statistics.fmean(ordered))}"]
    if not spans:
        return "{" + ", ".join(parts) + "}"
    parts += [f"over_{c}: {_share(sum(1 for v in ordered if v > c), len(ordered))}" for c in _SPAN_CUTS]
    hist: Counter[int] = Counter(int(v) for v in ordered)
    parts.append("hist: {" + ", ".join(f"{k}: {hist[k]}" for k in sorted(hist)) + "}")
    return "{" + ", ".join(parts) + "}"


Selection = list[tuple[Movement, Window]]


def _select(movements: list[Movement], slot: str, subset: str, population: str) -> Selection:
    out: Selection = []
    for m in movements:
        w: Window | str = m.window(slot)
        if isinstance(w, str) or (subset == "imit" and not w.imitative):
            continue
        if population != _POOLED and m.population != population:
            continue
        out.append((m, w))
    return out


def _grouped(movements: list[Movement], slot: str, cell: Callable[[Selection], str],
             indent: int, split_length: bool = False) -> list[str]:
    """subset -> [length class ->] population -> cell, as indented YAML lines."""
    pad: str = " " * indent
    pops: tuple[str, ...] = tuple(p for p, _, _, _ in _POPULATIONS) + (_POOLED,)
    lines: list[str] = []
    for subset in _SUBSETS:
        lines.append(f"{pad}{subset}:")
        if not split_length:
            lines += [f"{pad}  {p}: {cell(_select(movements, slot, subset, p))}" for p in pops]
            continue
        for cls in _LENGTH_CLASSES:
            short: bool = cls == _LENGTH_CLASSES[0]
            lines.append(f"{pad}  {cls}:")
            for p in pops:
                sel: Selection = [(m, w) for m, w in _select(movements, slot, subset, p) if (m.bars <= 1) == short]
                lines.append(f"{pad}    {p}: {cell(sel)}")
    return lines


def _line_cell(role: str, metric: str) -> Callable[[Selection], str]:
    def cell(sel: Selection) -> str:
        if metric == "span":
            return _summary([w.shapes[role].span for _, w in sel], spans=True)
        if metric == "per_bar":
            return _summary([w.shapes[role].span / float(m.bars) for m, w in sel])
        shapes: list[Shape] = [w.shapes[role] for _, w in sel]
        if not shapes:
            return "{n: 0}"
        signs: Counter[str] = Counter("down" if s.net < 0 else "flat" if s.net == 0 else "up" for s in shapes)
        return ("{" + f"n: {len(shapes)}, span_st: {_summary([s.span_st for s in shapes])}, "
                f"notes: {_summary([s.notes for s in shapes])}, leap: {_summary([s.leap for s in shapes])}, "
                f"wide_windows: {sum(1 for s in shapes if s.wide)}, wide_total: {sum(s.wide for s in shapes)}, "
                f"net: {_summary([s.net for s in shapes])}, "
                f"net_sign: {{down: {signs['down']}, flat: {signs['flat']}, up: {signs['up']}}}" + "}")
    return cell


def _pair_cell(index: int) -> Callable[[Selection], str]:
    def cell(sel: Selection) -> str:
        pairs: list[Pair] = [w.pairs[index] for _, w in sel]
        if not pairs:
            return "{n: 0}"
        samples: int = sum(p.samples for p in pairs)
        return ("{" + f"n: {len(pairs)}, med: {_summary([p.med for p in pairs])}, "
                f"min: {_summary([p.low for p in pairs])}, max: {_summary([p.high for p in pairs])}, "
                f"gap: {_summary([p.gap for p in pairs])}, samples: {samples}, "
                f"crossed_share: {_share(sum(p.crossed for p in pairs), samples)}, "
                f"unison_share: {_share(sum(p.unison for p in pairs), samples)}, "
                f"windows_crossing: {sum(1 for p in pairs if p.crossed)}" + "}")
    return cell


def _counts(key: Callable[[Window], str]) -> Callable[[Selection], str]:
    def cell(sel: Selection) -> str:
        c: Counter[str] = Counter(key(w) for _, w in sel)
        return "{" + ", ".join(f"'{k}': {c[k]}" for k in sorted(c)) + "}"
    return cell


def _outer_cell(sel: Selection) -> str:
    return ("{" + f"steps: {_summary([w.outer_steps for _, w in sel], spans=True)}, "
            f"semitones: {_summary([w.outer_st for _, w in sel])}" + "}")


def _used(movements: list[Movement], slot: str) -> list[tuple[Movement, Window]]:
    return [(m, w) for m in movements if not isinstance(w := m.window(slot), str)]


# ------------------------------------------------------------------ emission

def _shape_flow(s: Shape) -> str:
    return (f"{{span: {s.span}, span_st: {s.span_st}, notes: {s.notes}, leap: {s.leap}, "
            f"wide: {s.wide}, net: {s.net}}}")


def _window_flow(w: Window | str) -> str:
    if isinstance(w, str):
        return f"'skip: {w}'"
    pairs: str = ", ".join(
        f"{{upper: {p.upper}, lower: {p.lower}, n: {p.samples}, med: {_fmt(p.med)}, min: {p.low}, "
        f"max: {p.high}, crossed: {p.crossed}, unison: {p.unison}, gap: {_fmt(p.gap)}}}" for p in w.pairs)
    shapes: str = ", ".join(f"{role}: {_shape_flow(s)}" for role, s in w.shapes.items())
    return (f"{{imit: {str(w.imitative).lower()}, intruder: {str(w.intruder).lower()}, "
            f"order: '{w.order}', lowest: {w.voices[-1].role}, outer_steps: {w.outer_steps}, "
            f"outer_st: {w.outer_st}, {shapes}, pairs: [{pairs}]}}")


def _movement_lines(m: Movement) -> list[str]:
    return [f"  - bwv: {m.bwv}", f"    population: {m.population}", f"    metre: '{m.metre[0]}/{m.metre[1]}'",
            f"    L: '{m.length}'", f"    L_beats: '{m.beats}'", f"    L_bars: '{m.bars}'",
            f"    entries: [{', '.join(map(str, m.entries))}]", f"    ranks: [{', '.join(map(str, m.ranks))}]",
            f"    bass_entry: {m.ranks.index(len(m.ranks)) + 1}",
            f"    w2: {_window_flow(m.w2)}", f"    w3: {_window_flow(m.w3)}"]


def _skips(movements: list[Movement], slot: str) -> str:
    c: Counter[str] = Counter(w for m in movements if isinstance(w := m.window(slot), str))
    return "{" + ", ".join(f"'{k}': {c[k]}" for k in sorted(c)) + "}"


def _census(movements: list[Movement]) -> list[str]:
    """The skip, use, intruder and chordal-onset counts of one detector's windows."""
    used: dict[str, list[Window]] = {s: [w for _, w in _used(movements, s)] for s in ("w2", "w3")}
    chordal: Counter[str] = Counter()
    for slot, windows in used.items():
        for w in windows:
            for v in w.voices:
                chordal[f"{slot}_{v.role}"] += v.chordal
    return [
        f"  skipped: {{window_2: {_skips(movements, 'w2')}, window_3: {_skips(movements, 'w3')}}}",
        f"  used: {{window_2: {len(used['w2'])}, window_2_imit: {sum(w.imitative for w in used['w2'])}, "
        f"window_3: {len(used['w3'])}, window_3_imit: {sum(w.imitative for w in used['w3'])}}}",
        f"  intruders: {{window_2: {sum(w.intruder for w in used['w2'])}, window_3: {sum(w.intruder for w in used['w3'])}}}",
        "  chordal_onsets: {" + ", ".join(f"{k}: {chordal[k]}" for k in sorted(chordal)) + "}",
    ]


def _meta(movements: list[Movement], *, stamp_json: str, rev: str, clean: bool) -> list[str]:
    return [
        "meta:",
        f"  tool: {Path(__file__).resolve().relative_to(_ROOT).as_posix()}",
        f"  git_rev: {rev}",
        f"  git_worktree_clean: {str(clean).lower()}",
        f"  corpus: {stamp_json}",
        "  population: 'preferred movements of BWV 772-786 (invention), 787-801 (sinfonia), 846-893 (fugue);"
        " junk notes excluded; read by analysis.device.extract_countersubject_io.read_movements'",
        f"  movements: {len(movements)}",
        "  per_population: {" + ", ".join(
            f"{p}: {sum(1 for m in movements if m.population == p)}" for p, _, _, _ in _POPULATIONS) + "}",
        "  definitions:",
        "    entries: 'actuators by first sounding onset (tie: lower ordinal): A, B, C; L = onset(B) - onset(A)'",
        "    subject: 'A over [onset(A), onset(B))'",
        "    window_2: '[onset(B), onset(B) + L): answer = B, cs1 = A'",
        "    window_3: '[onset(C), onset(C) + L): entry = C, cs1 = B, cs2 = A'",
        f"    skip_order: 'w3: fewer than three actuators; L under one beat; per countersubject line (w2 cs1; w3 cs1"
        f" then cs2): silent > half the window, then fewer than {_MIN_ATTACKS} attacks'",
        "    reduction: 'voices ranked by median attacked MIDI in the window (tie: earlier entry above); top keeps"
        " highest note per onset, bottom lowest, middle highest'",
        "    span: 'max - min diatonic position (sharp spelling in C major / A minor) over the attacks in the window'",
        f"    wide: 'moves of >= {_WIDE_LEAP_STEPS} diatonic steps'",
        "    over_N: 'share of windows with span > N'",
        "    per_bar: 'span / (L in bars)'",
        f"    imit: 'the entering line (w2 B, w3 C) matches A head: first {_HEAD_MOVES} IOIs and move signs'",
        "    intruder: 'a later entry (w2: C+, w3: D+) first sounds inside the window'",
        "    pair: 'adjacent ranked voices; upper minus lower sounding MIDI at every attack of either; gap ="
        " difference of the rank medians'",
        "    outer: 'max - min over every attack of all three window-3 lines'",
        "    bass_entry: 'entry position of the actuator with the lowest whole-movement median MIDI'",
        "    quantiles: 'linear interpolation between order statistics (Hyndman-Fan type 7)'",
        *_census(movements),
    ]


def _tables(movements: list[Movement]) -> list[str]:
    lines: list[str] = []
    for title, metric, split in (("span", "span", False), ("span_per_bar", "per_bar", False),
                                 ("span_by_length", "span", True), ("span_per_bar_by_length", "per_bar", True),
                                 ("line_shape", "shape", False)):
        lines.append(f"{title}:")
        for name, slot, role in _LINE_TABLES:
            lines.append(f"  {name}:")
            lines += _grouped(movements, slot, _line_cell(role, metric), 4, split_length=split)
    lines.append("vertical:")
    for name, slot, cell in (
            ("w2_pair", "w2", _pair_cell(0)), ("w3_upper_pair", "w3", _pair_cell(0)),
            ("w3_lower_pair", "w3", _pair_cell(1)), ("w3_outer", "w3", _outer_cell),
            ("w2_order", "w2", _counts(lambda w: w.order)), ("w3_order", "w3", _counts(lambda w: w.order)),
            ("w3_lowest", "w3", _counts(lambda w: w.voices[-1].role)),
            ("w3_upper_pair_roles", "w3", _counts(lambda w: f"{w.pairs[0].upper}>{w.pairs[0].lower}")),
            ("w3_lower_pair_roles", "w3", _counts(lambda w: f"{w.pairs[1].upper}>{w.pairs[1].lower}"))):
        lines.append(f"  {name}:")
        lines += _grouped(movements, slot, cell, 4)
    return lines


def _entry_order(movements: list[Movement]) -> list[str]:
    lines: list[str] = ["entry_order:"]
    for p in tuple(p for p, _, _, _ in _POPULATIONS) + (_POOLED,):
        ms: list[Movement] = [m for m in movements if p == _POOLED or m.population == p]
        c: Counter[str] = Counter(f"{len(m.entries)}v bass entry {m.ranks.index(len(m.ranks)) + 1}" for m in ms)
        lines.append(f"  {p}: {{" + ", ".join(f"'{k}': {c[k]}" for k in sorted(c)) + "}")
    return lines


def _bwvs(numbers: list[int]) -> str:
    return "[" + ", ".join(map(str, numbers)) + "]"


def _entries_flow(entries: tuple[Entry, ...], bar: Fraction, *, heads: bool) -> str:
    """Entries as [{actuator, bar (1-based; 0 = anacrusis), at (whole notes into the bar)[, head]}]."""
    return "[" + ", ".join(
        f"{{actuator: {e.ordinal}, bar: {e.onset // bar + 1}, at: '{e.onset % bar}'"
        + (f", head: {e.head}" if heads else "") + "}" for e in entries) + "]"


def _imitation_meta(first: list[Movement], imitation: list[Movement], lost: dict[str, list[int]],
                    chordal: int) -> list[str]:
    pops: tuple[str, ...] = tuple(p for p, _, _, _ in _POPULATIONS)
    no_leader: str = ", ".join(
        f"{p}: {_bwvs([m.bwv for m in imitation if m.population == p and not m.located])}" for p in pops)
    contributing: str = ", ".join(
        f"{name}: {{" + ", ".join(f"{p}: {sum(1 for m, _ in _used(imitation, slot) if m.population == p)}"
                                  for p in pops) + "}"
        for slot, name in (("w2", "window_2"), ("w3", "window_3")))
    relaxed: str = ", ".join(
        f"entry_{k + 1}: {_bwvs([m.bwv for m in imitation if len(m.located) > k and m.located[k].head == 'relaxed'])}"
        for k in (1, 2))
    return [
        "meta:",
        f"  max_search_bars: {_MAX_SEARCH_BARS}",
        "  definitions:",
        "    reduction_for_heads: 'each actuator keeps its highest note per onset'",
        f"    head: 'at an attack, the next {_HEAD_MOVES} inter-onset intervals and {_HEAD_MOVES} move signs (+1/0/-1)'",
        "    statement: 'at an attack of another actuator a whole number of beats from t1, a head equal to it (exact),"
        " or equal but for the first inter-onset interval (relaxed: a shortened or lengthened first note); no"
        " inversion, no sign change'",
        f"    leader: 'actuators by first onset (tie: lower ordinal); the first X whose head at its first onset t1 is"
        f" stated in another actuator at an onset in (t1, t1 + {_MAX_SEARCH_BARS} bars]'",
        "    entry_2: 'the earliest such statement (tie: lower ordinal): Y at t2; L = t2 - t1'",
        "    entry_3: 'the earliest statement of X head in a third actuator Z at an onset > t2 (unbounded)'",
        "    windows: 'window 2 = [t2, t2 + L): answer = Y, cs1 = X, subject = X over [t1, t2); window 3 ="
        " [t3, t3 + L): entry = Z, cs1 = Y, cs2 = X'",
        "    skip_order: 'w2: no leader; L under one beat; cs1 checks. w3: fewer than three actuators; no leader;"
        " L under one beat; no third entry; cs1 then cs2 checks (the census rules)'",
        "    imit: 'the entering line head at the window start equals X head at t1 exactly (relaxed statements"
        " drop out)'",
        "    intruder: 'an actuator outside the window voices attacks inside the window'",
        "    entries: 'actuator, 1-based bar (0 = anacrusis), at = whole notes into the bar; first_onset = the"
        " census A, B, C; agree = both name the same actuators at the same onsets'",
        "    lost: 'movements whose located entries would change were inverted heads (all signs negated), a single"
        " changed sign, or a statement off the leader place in the beat (unaligned) also accepted'",
        "    head_chordal_onsets: 'onsets, over every whole stream, where an actuator attacks more than one note'",
        "    other: 'span, reduction, pair, outer, quantiles: as the census meta.definitions'",
        f"  no_leader: {{{no_leader}}}",
        f"  contributing: {{{contributing}}}",
        f"  relaxed: {{{relaxed}}}",
        f"  head_chordal_onsets: {chordal}",
        "  lost: {" + ", ".join(f"{name}: {_bwvs(bwvs)}" for name, bwvs in lost.items()) + "}",
        f"  disagree: {_bwvs([m.bwv for f, m in zip(first, imitation) if not _agree(f, m)])}",
        *_census(imitation),
    ]


def _imitation_lines(m: Movement, first: Movement) -> list[str]:
    bar: Fraction = Fraction(*m.metre)
    lengths: list[str] = ([f"    L: '{m.length}'", f"    L_beats: '{m.beats}'", f"    L_bars: '{m.bars}'"]
                          if m.located else ["    L: null", "    L_beats: null", "    L_bars: null"])
    return [f"  - bwv: {m.bwv}", f"    population: {m.population}", f"    metre: '{m.metre[0]}/{m.metre[1]}'",
            *lengths,
            f"    first_onset: {_entries_flow(first.located[:_WINDOW_3_VOICES], bar, heads=False)}",
            f"    imitation: {_entries_flow(m.located, bar, heads=True)}",
            f"    agree: {str(_agree(first, m)).lower()}",
            f"    ranks: [{', '.join(map(str, m.ranks))}]",
            f"    w2: {_window_flow(m.w2)}", f"    w3: {_window_flow(m.w3)}"]


def _imitation_block(first: list[Movement], imitation: list[Movement], lost: dict[str, list[int]],
                     chordal: int) -> list[str]:
    body: list[str] = _imitation_meta(first, imitation, lost, chordal) + _tables(imitation) + ["movements:"]
    body += [line for f, m in zip(first, imitation) for line in _imitation_lines(m, f)]
    return [f"{_IMITATION}:"] + ["  " + line for line in body]


def _span_draw(imitation: list[Movement]) -> list[str]:
    """The solver's contract: one [notes, span] pair per pooled countersubject line, per L class, over the
    imitation windows, sorted ascending by (notes, span)."""
    slots: dict[str, tuple[str, str]] = {name: (slot, role) for name, slot, role in _LINE_TABLES}
    lines: list[str] = ["span_draw:", f"  population: {_IMITATION}",
                        f"  roles: [{', '.join(_DRAW_ROLES)}]", "  classes:"]
    floor: int = 0
    pooled: int = 0
    for bound in _DRAW_CLASS_BARS:
        pairs: list[tuple[int, int]] = []
        for name in _DRAW_ROLES:
            slot, role = slots[name]
            pairs += [(w.shapes[role].notes, w.shapes[role].span)
                      for m, w in _used(imitation, slot) if floor < m.bars <= bound]
        assert pairs, f"span_draw class ({floor}, {bound}] bars holds no countersubject line"
        lines += [f"    - length_bars: {bound}", f"      n: {len(pairs)}", "      lines:"]
        lines += [f"        - [{notes}, {span}]" for notes, span in sorted(pairs)]
        pooled += len(pairs)
        floor = bound
    lines_total: int = sum(len(_used(imitation, slots[name][0])) for name in _DRAW_ROLES)
    assert pooled == lines_total, (
        f"span_draw classes hold {pooled} lines of {lines_total}: an L lies outside every class "
        f"(max search {_MAX_SEARCH_BARS} bars should cap it)")
    return lines


def _adjacent_distance_max(imitation: list[Movement]) -> list[str]:
    """The per-window maximum adjacent-pair distance: its largest value, where, and its q50 / q90."""
    peaks: list[tuple[int, int, str, str]] = []
    for m in imitation:
        for slot in ("w2", "w3"):
            w: Window | str = m.window(slot)
            if isinstance(w, str):
                continue
            top: Pair = max(w.pairs, key=lambda p: p.high)
            peaks.append((top.high, m.bwv, slot, f"{top.upper}>{top.lower}"))
    assert peaks, "no imitation-located window to measure adjacent distances over"
    best: tuple[int, int, str, str] = max(peaks, key=lambda p: p[0])
    ordered: list[float] = sorted(float(p[0]) for p in peaks)
    return ["adjacent_distance_max:", f"  semitones: {best[0]}", f"  bwv: {best[1]}", f"  window: {best[2]}",
            f"  pair: '{best[3]}'", f"  windows: {len(peaks)}",
            *[f"  q{q}: {_fmt(_quantile(ordered, q))}" for q in _DRAW_QUANTILES]]


def _emit(movements: list[Movement], imitation: list[Movement], lost: dict[str, list[int]], chordal: int, *,
          stamp_json: str, rev: str, clean: bool) -> str:
    header: list[str] = [
        "# The SPAN and VERTICAL PLACEMENT of Bach's countersubject lines through the first three entries",
        "# of an exposition -- subject, answer + CS1 (window 2), third entry + CS1 + CS2 (window 3) -- over",
        "# the preferred inventions, sinfonias and WTC fugues, under two entry detectors: the FIRST-ONSET",
        "# census (the top-level tables, kept for comparability) and IMITATION-LOCATED entries",
        "# (`imitation_located`: the leader's head stated in another actuator). `span_draw` pools the",
        "# imitation-located countersubject lines as [notes, span] by subject length and is READ LIVE by the",
        "# counterpoint solver's span law (src/counterpoint/span_draw.py); `adjacent_distance_max` sits beside it.",
        "# Register-free: spans in diatonic steps of the key-transposed sharp spelling, distances in",
        "# semitones. Definitions: meta.definitions, imitation_located.meta.definitions, the tool's docstring",
        "# and data/mined/_corpus/_readme.md. BWV 873's catalogue key is CORRECT as of 2026-09-21: it read",
        "# C-sharp major for a C-sharp minor fugue until it was fixed at source (#0523). A span or a leap is",
        "# a letter count, so a key respelling moves no value here by more than a letter at a chromatic",
        "# tone. Regenerable: python tools/research/mine_countersubject_span.py",
    ]
    body: list[str] = _meta(movements, stamp_json=stamp_json, rev=rev, clean=clean) + _tables(movements)
    body += _entry_order(movements)
    body += ["movements:"] + [line for m in movements for line in _movement_lines(m)]
    body += _imitation_block(movements, imitation, lost, chordal)
    body += _span_draw(imitation) + _adjacent_distance_max(imitation)
    return "\n".join(header + body) + "\n"


# ------------------------------------------------------------------ report

def _report(movements: list[Movement]) -> None:
    print(f"{'BWV':>4} {'pop':<10} {'metre':>5} {'L_bars':>6} {'entries':<12} {'ranks':<10} "
          f"{'w2':<40} {'w3':<60}")
    for m in movements:
        cells: list[str] = []
        for slot in ("w2", "w3"):
            w: Window | str = m.window(slot)
            if isinstance(w, str):
                cells.append(f"skip: {w}")
                continue
            spans: str = " ".join(f"{r}={s.span}" for r, s in w.shapes.items())
            cells.append(f"{spans} {'I' if w.imitative else '-'}{'X' if w.intruder else ''}"
                         + ("" if slot == "w2" else f" low={w.voices[-1].role} outer={w.outer_steps}"))
        print(f"{m.bwv:>4} {m.population:<10} {m.metre[0]:>2}/{m.metre[1]:<2} {str(m.bars):>6} "
              f"{','.join(map(str, m.entries)):<12} {','.join(map(str, m.ranks)):<10} {cells[0]:<40} {cells[1]}")


def _where(entries: tuple[Entry, ...], bar: Fraction) -> str:
    return " ".join(f"{e.ordinal}@{e.onset // bar + 1}+{e.onset % bar}{'' if e.head in ('first', 'leader') else e.head[0]}"
                    for e in entries)


def _imitation_report(first: list[Movement], imitation: list[Movement]) -> None:
    print(f"\n{'BWV':>4} {'pop':<10} {'first-onset A B C':<34} {'imitation X Y Z':<38} {'L_bars':>6} "
          f"{'w2':<14} {'w3':<20}")
    for f, m in zip(first, imitation):
        bar: Fraction = Fraction(*m.metre)
        cells: list[str] = [w if isinstance(w := m.window(s), str)
                            else " ".join(f"{r}={x.span}" for r, x in w.shapes.items() if r.startswith("cs"))
                            for s in ("w2", "w3")]
        print(f"{m.bwv:>4} {m.population:<10} {_where(f.located[:_WINDOW_3_VOICES], bar):<34} "
              f"{_where(m.located, bar):<38} {str(m.bars):>6} {'' if _agree(f, m) else '*'}{cells[0]:<14} {cells[1]}")


def _git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(_ROOT), *args], capture_output=True, text=True,
                          check=True).stdout.strip()


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", type=Path, default=Path(_DEFAULT_DB))
    ap.add_argument("--out", type=Path, default=Path(_DEFAULT_OUT))
    args = ap.parse_args(argv)
    assert args.db.is_file(), (
        f"corpus DB not found: {args.db}. The canonical corpus is gitignored and lives in the main "
        f"checkout only (CLAUDE.md); run this measurement with --db pointing at it.")
    rev: str = _git("rev-parse", "HEAD")
    clean: bool = _git("status", "--porcelain") == ""
    conn = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
    pieces: list[Piece] = [_piece(row, notes) for row, notes in read_movements(conn)]
    stamp_json: str = json.dumps(to_json(stamp_of(conn, args.db.name)))
    conn.close()
    movements: list[Movement] = [_movement(p) for p in pieces]
    located: list[tuple[Entry, ...]] = [_locate(p, _CENSUS_RULE) for p in pieces]
    imitation: list[Movement] = [_imitation(p, e) for p, e in zip(pieces, located)]
    lost: dict[str, list[int]] = {rule.name: [p.bwv for p, e in zip(pieces, located) if _key(_locate(p, rule)) != _key(e)]
                                  for rule in _LOSS_RULES}
    chordal: int = sum(sum(1 for c in Counter(n.onset for n in s).values() if c > 1)
                       for p in pieces for s in p.streams.values())
    _report(movements)
    _imitation_report(movements, imitation)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(_emit(movements, imitation, lost, chordal, stamp_json=stamp_json, rev=rev, clean=clean),
                        encoding="utf-8")
    print(f"\n{args.out}: {len(movements)} movements")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
