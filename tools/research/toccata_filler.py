# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as
# one report; cutting it at a statement count would scatter them away from the report.

"""The nine toccata fugues: what the FILLER is -- every outer-line strike that is not the subject or countersubject.

    .venv\\Scripts\\python.exe tools\\research\\toccata_filler.py [--fugue 911/2 ...] [--no-miner] [--db <canonical.db>]
                                                        [--note <ours.note> ... --idea S TOP 1.1 1.4 ... [--ours-only]]

The ideas are toccata_fragments.md S6.2's cuts (911 plus its middle cell M, 914/4 plus its bariolage B, 915/3 plus
its oscillation T), traced over the TOP and BOTTOM lines (`toccata_fragments._lines`) by `toccata_ideas._scan`
(rhythm >= 0.85; an EXACT or VARIANT hit, step classes >= 0.6, counts). Measured, per fugue, over its own bars:

  1. SHARES. A strike inside an EXACT/VARIANT hit of any idea, in either line, is IDEA; every other is FILLER.
     A strike is (tick, pitch): where one voice sounds alone it is in both lines and is counted once. Also the
     share of ALL the fugue's notes (inner parts included) that are outer-line strikes at all.
  2. FIGURES. Filler is cut into RUNS (maximal consecutive filler strikes in one line). Every filler strike gets
     ONE label, the first that claims it in this order: HELD (its inter-onset interval in the line is a beat or
     more); BARIOLAGE (a pitch struck every other note at least three times running); SEQUENCE (a cell of 3-8
     strikes stated three times back to back, `toccata_fragments._key` generic, the links free, not a plain
     scale); DERIVED (a 5-strike-or-longer proper sub-cell of an idea -- head, middle or tail -- with its rhythm
     equal and >= 60% of its step classes equal; a plain scale cell in even values is not a cell); BROKEN CHORD
     (>= 3 strikes, every interval a third to a fifth, the pitch classes inside one triad or seventh chord);
     SCALE (>= 4 strikes, every interval a step); STUB (a run of one or two strikes not held); OTHER. A run is
     named after the label of most of its strikes (>= half), else MIXED.
  3. SURFACE. Inter-onset values and interval classes, filler against idea; register against a CONCURRENT idea
     (the latest strike of the other line is an idea strike): which side and how far; harmonic role from
     `tNoteRole`, only for strikes under a `tHarmony` span (outside one every note reads `chord` by default).
  4. PLACE. A filler strike is ALONGSIDE an idea where any idea hit spans its tick in either line, else in a GAP
     (no idea sounding in an outer line: an episode, or an inner-voice entry the outer lines cannot see). Gaps are
     listed in bars with what they are made of.
  5. DERIVATION. The share of filler inside a derived window (not exclusive), against two CONTROLS: the fugue's
     own cells with their step classes rotated one and two places (same rhythm, same mix of steps and leaps,
     another order: what the interval mix alone would match), and the OTHER eight fugues' cells. Also the share
     inside an exact repeated fragment (`toccata_fragments._fragments`, generic, 4-64 strikes, >= 3 times;
     `--no-miner` skips it).
  6. GIRAUD, GROULT & LEVE (ISMIR 2012) episodes: in each line, a pattern of the p strikes in one period (a
     quarter, half a bar, a bar, two bars) from the first strike at or after a quarter beat, repeated back to back
     for r = 2..4 occurrences; an interval matches on equal length (the inter-onset interval and the rest before the
     strike it arrives on) and QPI-similar pitch, the last one on pitch alone; a length mismatch fails the
     occurrence; score >= 0.5 p. An EPISODE is a repeat starting at the same onset with the same period in BOTH
     outer lines; overlapping ones of one period merge. Compared, as time, with section 4's gaps and idea spans.

Exit code 0 always: a measurement.
"""
from __future__ import annotations

import argparse
import sqlite3
import statistics
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from analysis.io.canonical_grid import MovementGrid, movement_grid
from toccata_fragments import (_GRAIN_PER_WHOLE, Entry, Note, _fragments, _key, _lines, _notes, _step_class,
                               note_source)
from toccata_ideas import Hit, Template, _classes_text, _cut, _scan
from toccata_t1_study import _DB

_RHYTHM_MIN: float = 0.85          # toccata_ideas' defaults: the S6.2 hit counts are read with these
_PITCH_MIN: float = 0.6
_CELL_MIN: int = 5                 # a derived cell is at least this many strikes
_CELL_AGREE: float = 0.6           # least share of equal step classes for a derived window
_SEQ_CELLS: range = range(3, 9)    # a sequence's cell, in strikes
_SEQ_STATEMENTS: int = 3
_SCALE_MIN: int = 4
_CHORD_MIN: int = 3
_BARIOLAGE_MIN: int = 5            # x a x b x: the pedal three times
_STUB_MAX: int = 2
_GAP_LIST_BARS: int = 2            # gaps this long or longer are listed
_LABELS: tuple[str, ...] = ("held", "bariolage", "sequence", "derived", "broken chord", "scale", "stub", "other")
_ROLES: tuple[str, ...] = ("chord", "passing", "neighbour", "suspension", "appoggiatura", "escape", "anticipation")
_CHORDS: tuple[frozenset[int], ...] = tuple(frozenset(s) for s in (
    (0, 4, 7), (0, 3, 7), (0, 3, 6), (0, 4, 8), (0, 4, 7, 10), (0, 3, 7, 10), (0, 3, 6, 10), (0, 3, 6, 9),
    (0, 4, 7, 11)))
_VALUE_NAMES: dict[Fraction, str] = {Fraction(1): "32nd", Fraction(2): "16th", Fraction(3): "dotted 16th",
                                     Fraction(4): "8th", Fraction(6): "dotted 8th", Fraction(8): "quarter",
                                     Fraction(12): "dotted quarter", Fraction(16): "half",
                                     Fraction(24): "dotted half", Fraction(32): "whole",
                                     Fraction(4, 3): "16th triplet", Fraction(8, 3): "8th triplet",
                                     Fraction(16, 3): "quarter triplet"}
_FUGUE_SQL: str = ("SELECT m.ID, m.time_num, m.time_den, f.ppq FROM vMovement m JOIN tFile f ON f.ID = m.file "
                   "WHERE m.catalog = 'BWV' AND m.catalog_number = ? AND m.ordinal = ?")
_ROLE_SQL: str = ("SELECT n.onset_tick, n.midiNote, r.role FROM tNote n JOIN tActuator a ON a.ID = n.actuator "
                  "JOIN tNoteRole r ON r.note_id = n.ID LEFT JOIN tNoteJunk j ON j.note = n.ID "
                  "WHERE a.movement = ? AND j.note IS NULL ORDER BY n.onset_tick, -n.midiNote")
_HARMONY_SQL: str = "SELECT onset, span FROM tHarmony WHERE movement = ? ORDER BY onset"
_LINES: tuple[str, str] = ("TOP", "BOTTOM")
_OURS: str = "ours"                 # the `bwv` of one of OUR fugues (`--note`): never in a control


@dataclass(frozen=True)
class Fugue:
    label: str
    bwv: str
    ordinal: int
    movement: int                  # asserted against vMovement
    last_bar: int
    ideas: tuple[tuple[str, str, str, str], ...]   # (letter, line, start, end), toccata_fragments.md S6.2


_FUGUES: tuple[Fugue, ...] = (
    Fugue("910/2", "910", 2, 1689, 88, (("S", "TOP", "1.2.5", "2.3"), ("C", "BOTTOM", "3.2.5", "4.2.75"))),
    Fugue("910/3", "910", 3, 1690, 56, (("S", "TOP", "1.1.5", "2.2.75"), ("C", "BOTTOM", "2.3", "4.1"))),
    Fugue("911/2", "911", 2, 1692, 143, (("S", "TOP", "1.2.5", "2.1.5"), ("C", "TOP", "4.1", "5.4.75"),
                                         ("M", "TOP", "1.3", "1.4.5"))),
    Fugue("913/2", "913", 2, 1696, 88, (("S", "TOP", "1.2.5", "2.1.5"), ("C", "TOP", "3.2", "4.4"))),
    Fugue("913/4", "913", 4, 1698, 151, (("S", "TOP", "1.1.5", "3.1"), ("C", "BOTTOM", "1.3.5", "3.1"))),
    Fugue("914/4", "914", 4, 1702, 65, (("S", "TOP", "1.1.25", "1.4.75"), ("B", "TOP", "2.1", "2.4.75"),
                                        ("C", "BOTTOM", "5.1", "5.3"))),
    Fugue("915/2", "915", 2, 1704, 50, (("S", "BOTTOM", "1.1.5", "2.1"), ("C", "TOP", "1.1.5", "1.3"))),
    Fugue("915/3", "915", 3, 1705, 111, (("S", "TOP", "1.2.6", "3.1"), ("T", "TOP", "3.2.6", "4.4.7"),
                                         ("C", "BOTTOM", "5.2.6", "7.1"))),
    Fugue("916/3", "916", 3, 1708, 97, (("S", "TOP", "1.3.5", "2.3.75"), ("C", "TOP", "4.3.5", "6.3.75"))),
)


@dataclass(frozen=True)
class Cell:
    name: str                      # e.g. "S2-6 middle"
    classes: tuple[int, ...]
    rhythm: tuple[Fraction, ...]

    @property
    def length(self) -> int:
        return len(self.classes) + 1


@dataclass  # L022-exempt: filled in passes (the cells, then the derivation) while the report is built
class Line:
    """One outer line over the fugue's bars, with everything read off it."""
    name: str
    entries: list[Entry]
    bars: list[int]
    cls: list[int]                 # step class from entry k to k+1
    rhy: list[Fraction]            # inter-onset interval from entry k to k+1, in 32nds
    idea: list[str]                # the idea letters an entry belongs to; '' for filler
    runs: list[tuple[int, int]]    # filler runs, inclusive index pairs
    label: list[str]               # the filler label of an entry; '' for an idea entry
    cell: dict[int, str]           # derived cover: entry index -> the longest own cell matching there
    claimed: dict[int, frozenset[str]]   # every label whose detector claims an entry, before the priority


@dataclass  # L022-exempt: filled in passes (the notes, then the outer-line share) while the report is built
class Read:
    fugue: Fugue
    ppq: int
    grid: MovementGrid
    bar_ticks: int
    beat32: Fraction
    lines: dict[str, Line]
    templates: list[Template]
    cells: list[Cell]
    hits: list[Hit]
    idea_spans: list[tuple[int, int]]    # merged tick spans where an idea sounds in an outer line
    end_tick: int
    notes_all: int
    notes_outer: int
    roles: dict[tuple[int, int], str]
    harmony: list[tuple[Fraction, Fraction]]
    offs: dict[tuple[int, int], int]     # (tick, pitch) -> the latest end of sounding of a note struck there


def _pct(a: float, b: float) -> str:
    return f"{100 * a / b:.0f}%" if b else "--"


def _cells(templates: list[Template]) -> list[Cell]:
    """Every proper sub-cell of every idea, `_CELL_MIN` strikes or more, longest first; a cell that is a plain
    run (one step class, one value) is left out, since any scale would match it."""
    seen: set[tuple] = set()
    out: list[Cell] = []
    for t in templates:
        n: int = t.length
        for a in range(n):
            for b in range(a + _CELL_MIN, n + 1):
                if b - a == n:
                    continue
                classes, rhythm = t.classes[a:b - 1], t.rhythm[a:b - 1]
                if len(set(classes)) == 1 and len(set(rhythm)) == 1:
                    continue
                if (classes, rhythm) in seen:
                    continue
                seen.add((classes, rhythm))
                where: str = "head" if a == 0 else "tail" if b == n else "middle"
                out.append(Cell(name=f"{t.letter}{a + 1}-{b} {where}", classes=classes, rhythm=rhythm))
    return sorted(out, key=lambda c: -c.length)


def _rotated(cells: list[Cell], by: int) -> list[Cell]:
    """The CONTROL cells: each cell's step classes rotated `by` places, its rhythm kept -- the same values and the
    same mix of steps and leaps in another order. A rotation that gives the cell back is left out."""
    out: list[Cell] = []
    for c in cells:
        shift: int = by % len(c.classes)
        classes: tuple[int, ...] = c.classes[shift:] + c.classes[:shift]
        if classes != c.classes:
            out.append(Cell(name=f"{c.name} rot{by}", classes=classes, rhythm=c.rhythm))
    return out


def _runs(idea: list[str]) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    start: int | None = None
    for k, letters in enumerate(idea + ["X"]):
        if not letters and start is None:
            start = k
        if letters and start is not None:
            out.append((start, k - 1))
            start = None
    return out


def _derived(line: Line, cells: list[Cell]) -> dict[int, str]:
    """Entry index -> the longest cell matching a window (inside one filler run) that covers it."""
    windows: dict[tuple[int, tuple[Fraction, ...]], list[int]] = {}
    lengths: set[int] = {c.length for c in cells}
    for i, j in line.runs:
        for s in range(i, j + 1):
            for c in lengths:
                if s + c - 1 <= j:
                    windows.setdefault((c, tuple(line.rhy[s:s + c - 1])), []).append(s)
    out: dict[int, str] = {}
    for cell in cells:
        for s in windows.get((cell.length, cell.rhythm), []):
            agree: int = sum(1 for q, cl in enumerate(cell.classes) if line.cls[s + q] == cl)
            if agree / len(cell.classes) < _CELL_AGREE:
                continue
            for k in range(s, s + cell.length):
                out.setdefault(k, cell.name)
    return out


def _fits_chord(pitches: list[int]) -> bool:
    pcs: set[int] = {p % 12 for p in pitches}
    return any(pcs <= {(r + x) % 12 for x in chord} for chord in _CHORDS for r in range(12))  # lawcheck: L028 a pitch-class wrap (an identity)


def _label_run(line: Line, i: int, j: int, *, beat32: Fraction, ppq: int) -> None:
    """Give every strike of the run i..j one label, the first in `_LABELS` that claims it."""
    p: list[int] = [e.pitch for e in line.entries]
    last: int = len(line.entries) - 1
    claims: dict[str, set[int]] = {name: set() for name in _LABELS}
    claims["held"] = {k for k in range(i, j + 1) if k < last and line.rhy[k] >= beat32}
    if j - i + 1 <= _STUB_MAX:
        claims["stub"] = set(range(i, j + 1))
    for k in range(i, j - _BARIOLAGE_MIN + 2):
        if p[k] == p[k + 2] == p[k + 4] and p[k] != p[k + 1]:
            claims["bariolage"].update(range(k, k + _BARIOLAGE_MIN))
    for c in _SEQ_CELLS:
        for s in range(i, j - _SEQ_STATEMENTS * c + 2):
            span: int = _SEQ_STATEMENTS * c
            keys = {_key(line.entries, s + q * c, c, match="generic", ppq=ppq) for q in range(_SEQ_STATEMENTS)}
            if len(keys) == 1 and len(set(line.cls[s:s + span - 1])) > 1:
                claims["sequence"].update(range(s, s + span))
    claims["derived"] = {k for k in range(i, j + 1) if k in line.cell}
    for s in range(i, j + 1):
        e: int = s
        while e < j and abs(line.cls[e]) in (2, 3) and _fits_chord(p[s:e + 2]):
            e += 1
        if e - s + 1 >= _CHORD_MIN:
            claims["broken chord"].update(range(s, e + 1))
        e = s
        while e < j and abs(line.cls[e]) == 1:
            e += 1
        if e - s + 1 >= _SCALE_MIN:
            claims["scale"].update(range(s, e + 1))
    for k in range(i, j + 1):
        line.claimed[k] = frozenset(name for name in _LABELS if k in claims[name])
        line.label[k] = next((name for name in _LABELS if k in claims[name]), "other")


def _merge(spans: list[tuple[int, int]]) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for lo, hi in sorted(spans):
        if out and lo <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], hi))
            continue
        out.append((lo, hi))
    return out


def _inside(spans: list[tuple[int, int]], tick: int) -> bool:
    k: int = bisect_right(spans, (tick, 1 << 62)) - 1
    return k >= 0 and spans[k][0] <= tick < spans[k][1]


def _read(db: sqlite3.Connection, fugue: Fugue) -> Read:
    row = db.execute(_FUGUE_SQL, (fugue.bwv, fugue.ordinal)).fetchone()
    assert row is not None and row[0] == fugue.movement, (
        f"{fugue.label}: vMovement gives {row}, expected movement {fugue.movement}; the corpus was rebuilt, "
        f"update _FUGUES")
    movement, num, den, ppq = (int(x) for x in row)
    return _build(fugue, movement_grid(db, movement), _notes(db, movement, ppq), ppq, (num, den),
                  {(int(t), int(p)): r for t, p, r in db.execute(_ROLE_SQL, (movement,))},
                  [(Fraction(o), Fraction(o) + Fraction(s)) for o, s in db.execute(_HARMONY_SQL, (movement,))])


def _read_note(path: Path, ideas: list[list[str]]) -> Read:
    """One of OUR 4/4 fugues (`note_movement`), its idea cuts given: no `tNoteRole`, no `tHarmony` (SURFACE's harmonic
    roles read nothing for it)."""
    grid, sounding, ppq = note_source(path)
    last_bar: int = grid.bar_beat(onset_tick=max(n.on for n in sounding))[0]
    fugue = Fugue(path.stem, _OURS, 0, 0, last_bar, tuple((i[0], i[1], i[2], i[3]) for i in ideas))
    return _build(fugue, grid, sounding, ppq, (4, 4), {}, [])


def _build(fugue: Fugue, grid: MovementGrid, sounding: list[Note], ppq: int, metre: tuple[int, int],
           roles: dict[tuple[int, int], str], harmony: list[tuple[Fraction, Fraction]]) -> Read:
    num, den = metre
    notes = [n for n in sounding if grid.bar_beat(onset_tick=n.on)[0] <= fugue.last_bar]
    full: dict[str, list[Entry]] = dict(zip(_LINES, _lines(notes)))
    grain: Fraction = Fraction(ppq * 4, _GRAIN_PER_WHOLE)
    templates: list[Template] = [_cut(full[side], grid, start=start, end=end, ppq=ppq, letter=letter,
                                      name=f"{letter} {side} {start}-{end}")
                                 for letter, side, start, end in fugue.ideas]
    hits: list[Hit] = [h for t in templates for name in _LINES
                       for h in _scan(t, full[name], name, grid, ppq=ppq, rhythm_min=_RHYTHM_MIN,
                                      pitch_min=_PITCH_MIN)
                       if h.grade != "RHYTHMIC" and h.bar <= fugue.last_bar]
    letters: dict[tuple[int, int], set[str]] = {}
    spans: list[tuple[int, int]] = []
    for h in hits:
        line: list[Entry] = full[h.line]
        n_strikes: int = h.template.length
        for e in line[h.start:h.start + n_strikes]:
            letters.setdefault((e.tick, e.pitch), set()).add(h.template.letter)
        after: int = h.start + n_strikes
        spans.append((line[h.start].tick, line[after].tick if after < len(line) else line[after - 1].tick + 1))
    cells: list[Cell] = _cells(templates)
    bar_whole: Fraction = Fraction(num, den)
    beat_whole: Fraction = Fraction(3, den) if num % 3 == 0 and num > 3 else Fraction(1, den)  # lawcheck: L028 the compound-metre test (a numerator in threes beats in dotted values), not a clock
    read = Read(fugue=fugue, ppq=ppq, grid=grid, bar_ticks=int(bar_whole * 4 * ppq),
                beat32=beat_whole * _GRAIN_PER_WHOLE, lines={}, templates=templates, cells=cells, hits=hits,
                idea_spans=_merge(spans), end_tick=max(n.off for n in notes), notes_all=len(notes), notes_outer=0,
                roles=roles, harmony=harmony, offs={})
    for n in notes:
        read.offs[(n.on, n.pitch)] = max(n.off, read.offs.get((n.on, n.pitch), n.off))
    for name in _LINES:
        entries: list[Entry] = full[name]
        idea: list[str] = ["".join(sorted(letters.get((e.tick, e.pitch), set()))) for e in entries]
        line = Line(name=name, entries=entries, bars=[grid.bar_beat(onset_tick=e.tick)[0] for e in entries],
                    cls=[_step_class(b.pitch - a.pitch) for a, b in zip(entries, entries[1:])],
                    rhy=[Fraction(b.tick - a.tick) / grain for a, b in zip(entries, entries[1:])],
                    idea=idea, runs=_runs(idea), label=["" for _ in entries], cell={}, claimed={})
        line.cell = _derived(line, cells)
        for i, j in line.runs:
            _label_run(line, i, j, beat32=read.beat32, ppq=ppq)
        read.lines[name] = line
    outer: set[tuple[int, int]] = {(e.tick, e.pitch) for ln in read.lines.values() for e in ln.entries}
    read.notes_outer = sum(1 for n in notes if (n.on, n.pitch) in outer)
    return read


def _pooled(read: Read) -> list[tuple[Line, int]]:
    """Every distinct strike (tick, pitch) once, read from the top line where it is in both."""
    seen: set[tuple[int, int]] = set()
    out: list[tuple[Line, int]] = []
    for name in _LINES:
        line: Line = read.lines[name]
        for k, e in enumerate(line.entries):
            if (e.tick, e.pitch) in seen:
                continue
            seen.add((e.tick, e.pitch))
            out.append((line, k))
    return out


def _filler(read: Read) -> list[tuple[Line, int]]:
    return [(ln, k) for ln, k in _pooled(read) if not ln.idea[k]]


def _value(v: Fraction) -> str:
    return _VALUE_NAMES.get(v, f"{v}/32")


def _top_values(counter: Counter, total: int, n: int = 3) -> str:
    return ", ".join(f"{_value(v)} {_pct(c, total)}" for v, c in counter.most_common(n))


def _census(classes: list[int]) -> str:
    counts: Counter = Counter(abs(c) for c in classes)
    return " / ".join(_pct(counts[c], len(classes)) for c in range(5))


def _harmonised(read: Read, tick: int) -> bool:
    at: Fraction = read.grid.offset(onset_tick=tick)
    k: int = bisect_right(read.harmony, (at, Fraction(1 << 62))) - 1
    return k >= 0 and read.harmony[k][0] <= at < read.harmony[k][1]


def _report_shares(reads: list[Read]) -> None:
    print("\n## 1. Idea and filler")
    print("| fugue | bars | notes | outer-line notes | top strikes | top filler | bottom strikes | bottom filler | "
          "distinct strikes | filler |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for r in reads:
        top, bottom = r.lines["TOP"], r.lines["BOTTOM"]
        pooled = _pooled(r)
        filler = _filler(r)
        tf = sum(1 for x in top.idea if not x)
        bf = sum(1 for x in bottom.idea if not x)
        print(f"| {r.fugue.label} | {r.fugue.last_bar} | {r.notes_all} | {_pct(r.notes_outer, r.notes_all)} | "
              f"{len(top.entries)} | {_pct(tf, len(top.entries))} | {len(bottom.entries)} | "
              f"{_pct(bf, len(bottom.entries))} | {len(pooled)} | {len(filler)} ({_pct(len(filler), len(pooled))}) |")


def _report_figures(reads: list[Read]) -> None:
    print("\n## 2. Filler figures (each distinct filler strike once, its first claiming label)")
    print("| fugue | filler | " + " | ".join(_LABELS) + " |")
    print("|---|---|" + "---|" * len(_LABELS))
    for r in reads:
        filler = _filler(r)
        counts: Counter = Counter(ln.label[k] for ln, k in filler)
        print(f"| {r.fugue.label} | {len(filler)} | " + " | ".join(_pct(counts[x], len(filler)) for x in _LABELS)
              + " |")
    print("\n### every detector's claim, not exclusive (a strike may be claimed by several)")
    print("| fugue | " + " | ".join(_LABELS[:6]) + " | none |")
    print("|---|" + "---|" * 7)
    for r in reads:
        filler = _filler(r)
        claims: Counter = Counter(x for ln, k in filler for x in ln.claimed[k])
        unclaimed: int = sum(1 for ln, k in filler if not ln.claimed[k] - {"stub"})
        print(f"| {r.fugue.label} | " + " | ".join(_pct(claims[x], len(filler)) for x in _LABELS[:6])
              + f" | {_pct(unclaimed, len(filler))} |")
    print("\n### runs (both lines; a bottom run that only repeats a top run, one voice alone, is dropped)")
    print("| fugue | runs | median strikes | longest | runs by majority label |")
    print("|---|---|---|---|---|")
    for r in reads:
        top_keys: set[tuple[int, int]] = {(e.tick, e.pitch) for e in r.lines["TOP"].entries}
        named: Counter = Counter()
        sizes: list[int] = []
        for ln in r.lines.values():
            for i, j in ln.runs:
                if ln.name == "BOTTOM" and all((e.tick, e.pitch) in top_keys for e in ln.entries[i:j + 1]):
                    continue
                sizes.append(j - i + 1)
                labels: Counter = Counter(ln.label[i:j + 1])
                best, count = labels.most_common(1)[0]
                named[best if 2 * count >= j - i + 1 else "mixed"] += 1
        print(f"| {r.fugue.label} | {len(sizes)} | {statistics.median(sizes):g} | {max(sizes)} | "
              + ", ".join(f"{k} {v}" for k, v in named.most_common()) + " |")


def _report_surface(reads: list[Read]) -> None:
    print("\n## 3a. Note values (inter-onset interval in the line): filler against idea")
    print("| fugue | filler | idea |")
    print("|---|---|---|")
    for r in reads:
        f_val: Counter = Counter()
        i_val: Counter = Counter()
        for ln, k in _pooled(r):
            if k >= len(ln.rhy):
                continue
            (i_val if ln.idea[k] else f_val)[ln.rhy[k]] += 1
        print(f"| {r.fugue.label} | {_top_values(f_val, sum(f_val.values()))} | "
              f"{_top_values(i_val, sum(i_val.values()))} |")
    print("\n## 3b. Interval classes, repeat / step / third / 4th-5th / wider")
    print("| fugue | filler (within a run) | idea (within a hit) |")
    print("|---|---|---|")
    for r in reads:
        f_cls: list[int] = []
        i_cls: list[int] = []
        for ln, k in _pooled(r):
            if k >= len(ln.cls):
                continue
            if not ln.idea[k] and not ln.idea[k + 1]:
                f_cls.append(ln.cls[k])
            if ln.idea[k] and ln.idea[k + 1]:
                i_cls.append(ln.cls[k])
        print(f"| {r.fugue.label} | {_census(f_cls)} | {_census(i_cls)} |")
    print("\n## 3c. Register against a concurrent idea in the other line")
    print("| fugue | filler with an idea under/over it | filler above the idea | median distance (semitones) | "
          "within an octave | beyond two octaves |")
    print("|---|---|---|---|---|---|")
    for r in reads:
        filler = _filler(r)
        dist: list[int] = []
        above: int = 0
        ticks: dict[str, list[int]] = {name: [e.tick for e in ln.entries] for name, ln in r.lines.items()}
        for ln, k in filler:
            other: Line = r.lines["BOTTOM" if ln.name == "TOP" else "TOP"]
            t: int = ln.entries[k].tick
            j: int = bisect_right(ticks[other.name], t) - 1
            if j < 0 or not other.idea[j]:
                continue
            d: int = ln.entries[k].pitch - other.entries[j].pitch
            dist.append(abs(d))
            above += d > 0
        print(f"| {r.fugue.label} | {_pct(len(dist), len(filler))} | {_pct(above, len(dist))} | "
              f"{statistics.median(dist) if dist else '--'} | {_pct(sum(1 for d in dist if d <= 12), len(dist))} | "
              f"{_pct(sum(1 for d in dist if d > 24), len(dist))} |")
    print("\n## 3d. Harmonic role (tNoteRole), strikes under a tHarmony span only")
    print("| fugue | harmonised | filler: " + " / ".join(_ROLES) + " | idea: same |")
    print("|---|---|---|---|")
    for r in reads:
        f_role: Counter = Counter()
        i_role: Counter = Counter()
        pooled = _pooled(r)
        for ln, k in pooled:
            e: Entry = ln.entries[k]
            if not _harmonised(r, e.tick) or (e.tick, e.pitch) not in r.roles:
                continue
            (i_role if ln.idea[k] else f_role)[r.roles[(e.tick, e.pitch)]] += 1
        fn, idn = sum(f_role.values()), sum(i_role.values())
        print(f"| {r.fugue.label} | {_pct(fn + idn, len(pooled))} | "
              + " / ".join(_pct(f_role[x], fn) for x in _ROLES) + " | "
              + " / ".join(_pct(i_role[x], idn) for x in _ROLES) + " |")


def _gaps(r: Read) -> list[tuple[int, int]]:
    start: int = min(ln.entries[0].tick for ln in r.lines.values())
    out: list[tuple[int, int]] = []
    cursor: int = start
    for lo, hi in r.idea_spans:
        if lo > cursor:
            out.append((cursor, lo))
        cursor = max(cursor, hi)
    if r.end_tick > cursor:
        out.append((cursor, r.end_tick))
    return out


def _report_place(reads: list[Read]) -> None:
    print("\n## 4. Where the filler sits")
    print("| fugue | filler alongside an idea | in a gap | gaps >= 1 bar | their bars (share of the fugue) | "
          "longest | derived, alongside / in gaps |")
    print("|---|---|---|---|---|---|---|")
    listing: list[str] = []
    for r in reads:
        filler = _filler(r)
        along = [(ln, k) for ln, k in filler if _inside(r.idea_spans, ln.entries[k].tick)]
        gap = [(ln, k) for ln, k in filler if not _inside(r.idea_spans, ln.entries[k].tick)]
        gaps = [(lo, hi, Fraction(hi - lo, r.bar_ticks)) for lo, hi in _gaps(r)]
        long_gaps = [g for g in gaps if g[2] >= 1]
        bars: Fraction = sum((g[2] for g in long_gaps), Fraction(0))
        der_a = sum(1 for ln, k in along if k in ln.cell)
        der_g = sum(1 for ln, k in gap if k in ln.cell)
        print(f"| {r.fugue.label} | {_pct(len(along), len(filler))} | {_pct(len(gap), len(filler))} | "
              f"{len(long_gaps)} | {float(bars):.1f} ({_pct(bars, r.fugue.last_bar)}) | "
              f"{float(max((g[2] for g in gaps), default=0)):.1f} | {_pct(der_a, len(along))} / "
              f"{_pct(der_g, len(gap))} |")
        for lo, hi, length in gaps:
            if length < _GAP_LIST_BARS:
                continue
            inside: Counter = Counter(ln.label[k] for ln, k in gap if lo <= ln.entries[k].tick < hi)
            total: int = sum(inside.values())
            b0, b1 = r.grid.bar_beat(onset_tick=lo)[0], r.grid.bar_beat(onset_tick=hi - 1)[0]
            listing.append(f"- {r.fugue.label} bars {b0}-{b1} ({float(length):.1f} bars): "
                           + ", ".join(f"{x} {_pct(c, total)}" for x, c in inside.most_common(3)))
    print(f"\n### gaps of {_GAP_LIST_BARS} bars or more, with their filler's three commonest labels")
    print("\n".join(listing) or "(none)")


def _report_derivation(reads: list[Read], *, miner: bool) -> None:
    print("\n## 5. Derivation: filler inside a window matching an idea's cell (not exclusive)")
    print("| fugue | cells | own cells | own cells rotated (mean of 1, 2) | other fugues' cells, mean | max (whose) | "
          "inside a repeated fragment | commonest own cells (filler strikes) |")
    print("|---|---|---|---|---|---|---|---|")
    for r in reads:
        filler = _filler(r)
        own: int = sum(1 for ln, k in filler if k in ln.cell)
        rotated: list[float] = []
        for by in (1, 2):
            covered_rot: dict[str, dict[int, str]] = {name: _derived(ln, _rotated(r.cells, by))
                                                      for name, ln in r.lines.items()}
            rotated.append(sum(1 for ln, k in filler if k in covered_rot[ln.name]) / len(filler))
        control: list[tuple[float, str]] = []
        for other in reads:
            if other is r or other.fugue.bwv == _OURS:
                continue    # the control is BACH's other fugues, for his rows and ours alike
            covered: dict[str, dict[int, str]] = {name: _derived(ln, other.cells) for name, ln in r.lines.items()}
            hit: int = sum(1 for ln, k in filler if k in covered[ln.name])
            control.append((hit / len(filler), other.fugue.label))
        mean: str = f"{100 * statistics.mean(c for c, _ in control):.0f}%" if control else "--"
        best: tuple[float, str] = max(control, default=(0.0, "--"))
        mined: str = "--"
        if miner:
            in_frag: int = 0
            frag_cover: dict[str, set[int]] = {}
            for name, ln in r.lines.items():
                frags = _fragments(ln.entries, match="generic", ppq=r.ppq, min_len=4, max_len=64, min_count=3)
                frag_cover[name] = {i for f in frags for s in f.starts for i in range(s, s + f.length)}
            in_frag = sum(1 for ln, k in filler if k in frag_cover[ln.name])
            mined = _pct(in_frag, len(filler))
        names: Counter = Counter(ln.cell[k] for ln, k in filler if k in ln.cell)
        cell_text: dict[str, str] = {c.name: _classes_text(c.classes) for c in r.cells}
        common: str = "; ".join(f"{n} `{cell_text[n]}` {c}" for n, c in names.most_common(3))
        print(f"| {r.fugue.label} | {len(r.cells)} | {_pct(own, len(filler))} | "
              f"{100 * statistics.mean(rotated):.0f}% | {mean} | "
              f"{100 * best[0]:.0f}% ({best[1]}) | {mined} | {common} |")


_QPI: tuple[tuple[int, int], ...] = ((1, 3), (3, 7), (6, 127))   # short, medium, large, in semitones, overlapping
_GGL_REPEATS: range = range(2, 5)       # occurrences r = 2, 3, 4 of the pattern
_GGL_TAU: float = 0.5                   # tau(p) = 0.5 p


def _qpi_similar(a: int, b: int) -> bool:
    """Giraud, Groult & Leve's QPI: unison only with unison; otherwise the same direction and one class (short
    1-3, medium 3-7, large 6+) holding both sizes. The classes overlap, so a third matches a step and a fourth."""
    if a == 0 or b == 0:
        return a == b
    return (a > 0) == (b > 0) and any(lo <= abs(a) <= hi and lo <= abs(b) <= hi for lo, hi in _QPI)


def _ggl_score(line: Line, offs: dict[tuple[int, int], int], e: int, o: int, p: int) -> int | None:
    """Intervals of the pattern at e matched by the occurrence at o, or None where a length differs. Interval i
    runs from strike i to i+1 and its LENGTH is that of the strike it arrives on (its inter-onset interval and the
    rest before it), so the pattern's first strike is never length-checked; the last interval, arriving on the
    next occurrence's first strike, is matched on pitch alone."""
    ent: list[Entry] = line.entries
    score: int = 0
    for i in range(p):
        a, b = e + i, o + i
        if i < p - 1:
            rest_a: int = max(0, ent[a + 1].tick - offs[(ent[a].tick, ent[a].pitch)])
            rest_b: int = max(0, ent[b + 1].tick - offs[(ent[b].tick, ent[b].pitch)])
            if line.rhy[a + 1] != line.rhy[b + 1] or rest_a != rest_b:
                return None
        score += _qpi_similar(ent[a + 1].pitch - ent[a].pitch, ent[b + 1].pitch - ent[b].pitch)
    return score


def _ggl_line(r: Read, line: Line, period: int) -> dict[int, tuple[int, int]]:
    """Start tick -> (end tick, r) of every partial harmonic sequence of one period in one line. Candidate starts:
    the first strike at or after each quarter beat; the pattern is the p strikes in one period from there."""
    ticks: list[int] = [e.tick for e in line.entries]
    out: dict[int, tuple[int, int]] = {}
    quarter: int = r.ppq
    first: int = r.grid.origin_tick + -(-(ticks[0] - r.grid.origin_tick) // quarter) * quarter
    for q in range(first, ticks[-1] + 1, quarter):
        e: int = bisect_right(ticks, q - 1)
        if e >= len(ticks) or ticks[e] in out:
            continue
        p: int = bisect_right(ticks, ticks[e] + period - 1) - e
        if p < 2:
            continue
        reached: int = 1
        for rep in _GGL_REPEATS:
            o: int = e + (rep - 1) * p
            if o + p >= len(ticks):
                break
            score: int | None = _ggl_score(line, r.offs, e, o, p)
            if score is None or score < _GGL_TAU * p:
                break
            reached = rep
        if reached >= 2:
            out[ticks[e]] = (ticks[e + reached * p], reached)
    return out


def _span_overlap(a: list[tuple[int, int]], b: list[tuple[int, int]]) -> int:
    return sum(max(0, min(hi, bhi) - max(lo, blo)) for lo, hi in a for blo, bhi in b)


def _report_ggl(reads: list[Read]) -> None:
    print("\n## 6. Episodes as partial harmonic sequences (Giraud, Groult & Leve, ISMIR 2012), both outer lines")
    print("| fugue | episodes | bars detected (share) | of it in our gaps | of it over an idea | our gaps >= 1 bar: "
          "touched / half covered | our gap time found |")
    print("|---|---|---|---|---|---|---|")
    listing: list[str] = []
    for r in reads:
        periods: dict[str, int] = {"quarter": r.ppq, "half bar": r.bar_ticks // 2, "bar": r.bar_ticks,
                                   "two bars": 2 * r.bar_ticks}
        episodes: list[tuple[int, int, str, int]] = []
        for pname, period in periods.items():
            top = _ggl_line(r, r.lines["TOP"], period)
            bottom = _ggl_line(r, r.lines["BOTTOM"], period)
            both: list[tuple[int, int, int]] = sorted((t, min(top[t][0], bottom[t][0]), min(top[t][1], bottom[t][1]))
                                                      for t in top.keys() & bottom.keys())
            merged: list[list[int]] = []
            for lo, hi, rep in both:
                if merged and lo < merged[-1][1]:
                    merged[-1][1] = max(merged[-1][1], hi)
                    merged[-1][2] = max(merged[-1][2], rep)
                    continue
                merged.append([lo, hi, rep])
            episodes.extend((lo, hi, pname, rep) for lo, hi, rep in merged)
        detected: list[tuple[int, int]] = _merge([(lo, hi) for lo, hi, _, _ in episodes])
        gaps: list[tuple[int, int]] = _gaps(r)
        long_gaps: list[tuple[int, int]] = [g for g in gaps if g[1] - g[0] >= r.bar_ticks]
        d_ticks: int = sum(hi - lo for lo, hi in detected)
        touched: int = sum(1 for g in long_gaps if _span_overlap([g], detected) > 0)
        half: int = sum(1 for g in long_gaps if 2 * _span_overlap([g], detected) >= g[1] - g[0])
        found: int = _span_overlap(long_gaps, detected)
        print(f"| {r.fugue.label} | {len(episodes)} | {d_ticks / r.bar_ticks:.1f} "
              f"({_pct(d_ticks, r.bar_ticks * r.fugue.last_bar)}) | {_pct(_span_overlap(detected, gaps), d_ticks)} | "
              f"{_pct(_span_overlap(detected, r.idea_spans), d_ticks)} | {touched}/{len(long_gaps)} / "
              f"{half}/{len(long_gaps)} | {_pct(found, sum(hi - lo for lo, hi in long_gaps))} |")
        for lo, hi, pname, rep in sorted(episodes):
            b0, b1 = r.grid.bar_beat(onset_tick=lo), r.grid.bar_beat(onset_tick=hi)
            listing.append(f"- {r.fugue.label} {b0[0]}.{float(b0[1]):g}-{b1[0]}.{float(b1[1]):g}: {pname}, r={rep}")
    print("\n### the detected episodes (from bar.beat to bar.beat, end exclusive; period; occurrences r)")
    print("\n".join(listing) or "(none)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fugue", action="append", choices=[f.label for f in _FUGUES],
                        help="a fugue to read (repeatable; default all nine); the control needs two or more")
    parser.add_argument("--no-miner", action="store_true", help="skip the repeated-fragment share (the slow part)")
    parser.add_argument("--db", type=Path, default=_DB)
    parser.add_argument("--note", type=Path, action="append", default=[],
                        help="one of OUR 4/4 fugues' .note, read as one more fugue (repeatable; its cuts by --idea)")
    parser.add_argument("--idea", nargs=4, action="append", default=[], metavar=("LETTER", "LINE", "START", "END"),
                        help="with --note: the idea cuts, as toccata_ideas.py takes them, the same for every --note")
    parser.add_argument("--ours-only", action="store_true", help="with --note: read none of Bach's fugues")
    args = parser.parse_args()
    assert bool(args.note) == bool(args.idea), "--note and --idea go together: our cuts are not in _FUGUES"
    assert not args.ours_only or args.note, "--ours-only needs --note"
    chosen: list[Fugue] = [f for f in _FUGUES if (not args.fugue or f.label in args.fugue) and not args.ours_only]
    reads: list[Read] = [_read_note(n, args.idea) for n in args.note]
    if chosen:
        assert args.db.is_file(), f"canonical.db not found at {args.db}; the DBs live in the main checkout's corpus/"
        db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
        reads = [_read(db, f) for f in chosen] + reads
    print(f"# Toccata fugue filler: {len(reads)} fugues; ideas by toccata_ideas (rhythm >= {_RHYTHM_MIN}, "
          f"pitch >= {_PITCH_MIN}), EXACT and VARIANT hits")
    for r in reads:
        print(f"- {r.fugue.label} (movement {r.fugue.movement}, bars 1-{r.fugue.last_bar}): "
              + "; ".join(f"{t.letter} {t.length} strikes `{_classes_text(t.classes)}`" for t in r.templates)
              + f"; {len(r.hits)} hits")
    _report_shares(reads)
    _report_figures(reads)
    _report_surface(reads)
    _report_place(reads)
    _report_derivation(reads, miner=not args.no_miner)
    _report_ggl(reads)


if __name__ == "__main__":
    main()
