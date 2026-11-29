# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as
# one report; cutting it at a statement count would scatter them away from the report.

"""Toccata fugues: what varies when Bach restates a subject or countersubject, the pitches or the rhythm.

    .venv\\Scripts\\python.exe tools\\research\\toccata_variation.py [--fugue 911/2 ...] [--db <canonical.db>]
    .venv\\Scripts\\python.exe tools\\research\\toccata_variation.py --note <ours.note> --idea S TOP 1.1 1.4.5 [--idea ...]

The operator (2026-10-08): *"i get the impression that the pitches can vary but the rhythm can't"*. The test is
symmetric. For every idea of every fugue (`_IDEAS`, the cuts of docs/Tier3_Design/toccata/toccata_fragments.md
S6.2), every window of the TOP and BOTTOM lines is scored against the idea on RHYTHM (share of equal inter-onset
intervals), PITCH (share of equal signed step classes) and CONTOUR (share of equal directions). A window RESEMBLES
the idea when its mean of rhythm and pitch is at least `_RESEMBLE` and neither is below `_FLOOR`; overlapping
resemblances keep the best. Each is then one of:

  IDENTICAL       rhythm 1, pitch 1
  PITCH-VARIED    rhythm 1, pitch < 1     (the operator's claim: this should dominate)
  RHYTHM-VARIED   rhythm < 1, pitch 1     (the claim says: rare)
  BOTH-VARIED     rhythm < 1, pitch < 1

Separately, AUGMENTED / DIMINISHED: windows whose every inter-onset interval is twice / half the idea's, with
pitch at least `_FLOOR` (a uniform scaling, which a position-by-position rhythm comparison scores as 0).

For the RHYTHM-VARIED and BOTH-VARIED windows the rhythm changes are listed (which value became which), and for the
PITCH-VARIED ones the interval changes: a matrix of the idea's step class against the played one (unsigned), the
direction flips, and the positions changed (first interval, last, inner), to give a variation operator its rules.

An idea whose rhythm is UNIFORM (one value throughout) is flagged: its rhythm matches any run, so its PITCH-VARIED
count measures the run texture, not a variation. Exit code 0 always: a measurement.
"""
from __future__ import annotations

import argparse
import sqlite3
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from analysis.io.canonical_grid import MovementGrid, movement_grid
from toccata_fragments import (_GRAIN_PER_WHOLE, _MOVEMENT_SQL, Entry, Note, _lines, _notes, _step_class,
                               note_source)
from toccata_ideas import Template, _classes_text, _cut, _share, _sign
from toccata_t1_study import _DB

_RESEMBLE: float = 0.75     # mean of rhythm and pitch shares for a window to resemble an idea
_FLOOR: float = 0.5         # ... with neither share below this
_CLASS_NAMES: tuple[str, ...] = ("R", "S", "3", "5", "W")
# (bwv, ordinal) -> (last fugue bar or None, [(letter, line, start, end)]): toccata_fragments.md S6.2.
_IDEAS: dict[str, tuple[int | None, list[tuple[str, str, str, str]]]] = {
    "910/2": (None, [("S", "TOP", "1.2.5", "2.3"), ("C", "BOTTOM", "3.2.5", "4.2.75")]),
    "910/3": (56, [("S", "TOP", "1.1.5", "2.2.75"), ("C", "BOTTOM", "2.3", "4.1")]),
    "911/2": (None, [("S", "TOP", "1.2.5", "2.1.5"), ("C", "TOP", "4.1", "5.4.75"), ("M", "TOP", "1.3", "1.4.5")]),
    "913/2": (None, [("S", "TOP", "1.2.5", "2.1.5"), ("C", "TOP", "3.2", "4.4")]),
    "913/4": (None, [("S", "TOP", "1.1.5", "3.1"), ("C", "BOTTOM", "1.3.5", "3.1")]),
    "914/4": (65, [("S", "TOP", "1.1.25", "1.4.75"), ("B", "TOP", "2.1", "2.4.75"), ("C", "BOTTOM", "5.1", "5.3")]),
    "915/2": (50, [("S", "BOTTOM", "1.1.5", "2.1"), ("C", "TOP", "1.1.5", "1.3")]),
    "915/3": (111, [("S", "TOP", "1.2.6", "3.1"), ("T", "TOP", "3.2.6", "4.4.7"), ("C", "BOTTOM", "5.2.6", "7.1")]),
    "916/3": (None, [("S", "TOP", "1.3.5", "2.3.75"), ("C", "TOP", "4.3.5", "6.3.75")]),
}


@dataclass(frozen=True)
class Window:
    line: str
    start: int
    bar: int
    rhythm: float
    pitch: float
    contour: float
    played: tuple[int, ...]
    iois: tuple[Fraction, ...]

    @property
    def kind(self) -> str:
        if self.rhythm == 1.0:
            return "IDENTICAL" if self.pitch == 1.0 else "PITCH-VARIED"
        return "RHYTHM-VARIED" if self.pitch == 1.0 else "BOTH-VARIED"


def _windows(t: Template, line: list[Entry], name: str, grid: MovementGrid, ppq: int,
             last_bar: int) -> list[tuple[int, list[Entry], tuple[int, ...], tuple[Fraction, ...]]]:
    """Every window of the idea's length inside the fugue: (start, entries, step classes, iois in 32nds)."""
    grain: Fraction = Fraction(ppq * 4, _GRAIN_PER_WHOLE)
    out = []
    for s in range(len(line) - t.length + 1):
        w: list[Entry] = line[s:s + t.length]
        if grid.bar_beat(onset_tick=w[0].tick)[0] > last_bar:
            break
        out.append((s, w, tuple(_step_class(b.pitch - a.pitch) for a, b in zip(w, w[1:])),
                    tuple(Fraction(b.tick - a.tick) / grain for a, b in zip(w, w[1:]))))
    return out


def _resemblances(t: Template, line: list[Entry], name: str, grid: MovementGrid, ppq: int,
                  last_bar: int) -> list[Window]:
    """Windows that resemble the idea, the best kept where they overlap."""
    found: list[Window] = []
    for s, w, classes, iois in _windows(t, line, name, grid, ppq, last_bar):
        r, p = _share(t.rhythm, iois), _share(t.classes, classes)
        if (r + p) / 2 < _RESEMBLE or min(r, p) < _FLOOR:
            continue
        found.append(Window(line=name, start=s, bar=grid.bar_beat(onset_tick=w[0].tick)[0], rhythm=r, pitch=p,
                            contour=_share(tuple(map(_sign, t.classes)), tuple(map(_sign, classes))),
                            played=classes, iois=iois))
    kept: list[Window] = []
    for w in sorted(found, key=lambda w: (w.rhythm + w.pitch, w.rhythm), reverse=True):
        if all(abs(w.start - k.start) >= t.length or w.line != k.line for k in kept):
            kept.append(w)
    return kept


def _scaled(t: Template, line: list[Entry], name: str, grid: MovementGrid, ppq: int, last_bar: int,
            factor: Fraction) -> list[int]:
    """Bars of windows whose rhythm is the idea's uniformly scaled by `factor`, pitch at least the floor."""
    target: tuple[Fraction, ...] = tuple(r * factor for r in t.rhythm)
    return [grid.bar_beat(onset_tick=w[0].tick)[0] for s, w, classes, iois in
            _windows(t, line, name, grid, ppq, last_bar) if iois == target and _share(t.classes, classes) >= _FLOOR]


def _report_idea(t: Template, lines: dict[str, list[Entry]], grid: MovementGrid, ppq: int, last_bar: int,
                 totals: Counter) -> None:
    uniform: bool = len(set(t.rhythm)) == 1
    found: list[Window] = [w for name, line in lines.items()
                           for w in _resemblances(t, line, name, grid, ppq, last_bar)]
    kinds: Counter = Counter(w.kind for w in found)
    flag: str = " UNIFORM RHYTHM (rhythm matches any run)" if uniform else ""
    print(f"\n### {t.name}: {t.length} strikes, `{_classes_text(t.classes)}`, rhythm "
          f"`{' '.join(str(r) for r in t.rhythm)}`{flag}")
    print(f"- resemblances {len(found)}: " + ", ".join(f"{k} {kinds[k]}" for k in
                                                       ("IDENTICAL", "PITCH-VARIED", "RHYTHM-VARIED", "BOTH-VARIED")))
    for factor, label in ((Fraction(2), "augmented"), (Fraction(1, 2), "diminished")):
        bars: list[int] = [b for name, line in lines.items() for b in _scaled(t, line, name, grid, ppq, last_bar,
                                                                                factor)]
        print(f"- {label} (x{factor}): {len(bars)}" + (f" at bars {sorted(bars)}" if bars else ""))
    if not uniform:
        totals.update(kinds)
    _rhythm_changes(t, [w for w in found if w.rhythm < 1.0])
    _pitch_changes(t, [w for w in found if w.kind == "PITCH-VARIED"])


def _rhythm_changes(t: Template, varied: list[Window]) -> None:
    """Which inter-onset values changed into which, over the rhythm-varied windows."""
    changes: Counter = Counter((str(a), str(b)) for w in varied for a, b in zip(t.rhythm, w.iois) if a != b)
    if not changes:
        return
    last: int = len(t.rhythm) - 1
    positions: Counter = Counter("first" if i == 0 else "last" if i == last else "inner"
                                 for w in varied for i, (a, b) in enumerate(zip(t.rhythm, w.iois)) if a != b)
    print("- rhythm changes (idea value -> played, in 32nds): " +
          ", ".join(f"{a}->{b} x{n}" for (a, b), n in changes.most_common(8)) +
          "; positions " + ", ".join(f"{k} {positions[k]}" for k in ("first", "inner", "last")))


def _pitch_changes(t: Template, varied: list[Window]) -> None:
    """The step-class changes over the pitch-varied windows: unsigned matrix, direction flips, positions."""
    if not varied:
        return
    matrix: Counter = Counter()
    flips: int = 0
    positions: Counter = Counter()
    last: int = len(t.classes) - 1
    for w in varied:
        for i, (a, b) in enumerate(zip(t.classes, w.played)):
            if a == b:
                continue
            matrix[(_CLASS_NAMES[abs(a)], _CLASS_NAMES[abs(b)])] += 1
            flips += int(_sign(a) * _sign(b) < 0)
            positions["first" if i == 0 else "last" if i == last else "inner"] += 1
    changed: int = sum(matrix.values())
    kept_steps: int = sum(1 for w in varied for a, b in zip(t.classes, w.played) if abs(a) == 1 and a == b)
    steps: int = sum(1 for w in varied for a in t.classes if abs(a) == 1)
    leaps_changed: int = sum(n for (a, _), n in matrix.items() if a in ("3", "5", "W"))
    leaps: int = sum(1 for w in varied for a in t.classes if abs(a) >= 2)
    print(f"- pitch-varied: {changed} interval changes over {len(varied)} windows; steps kept "
          f"{kept_steps}/{steps}, leaps changed {leaps_changed}/{leaps}; direction flips {flips}; positions "
          + ", ".join(f"{k} {positions[k]}" for k in ("first", "inner", "last")))
    print("- changes (idea class -> played class, unsigned): " +
          ", ".join(f"{a}->{b} x{n}" for (a, b), n in matrix.most_common(10)))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--fugue", nargs="*", default=sorted(_IDEAS), help="bwv/ordinal keys of _IDEAS")
    parser.add_argument("--db", type=Path, default=_DB)
    parser.add_argument("--note", type=Path, default=None, help="one of OUR 4/4 .note files instead of the corpus, "
                        "its ideas given by --idea")
    parser.add_argument("--idea", nargs=4, action="append", metavar=("LETTER", "LINE", "START", "END"),
                        help="with --note: an idea cut, as toccata_ideas.py takes it; repeatable")
    args = parser.parse_args()
    assert bool(args.note) == bool(args.idea), "--note and --idea go together: our cuts are not in _IDEAS"
    totals: Counter = Counter()
    # (label, grid, sounding notes, ppq, last fugue bar or None, idea cuts) per fugue read
    sources: list[tuple[str, MovementGrid, list[Note], int, int | None, list[tuple[str, str, str, str]]]] = []
    if args.note:
        grid, sounding, ppq = note_source(args.note)
        sources.append((args.note.name, grid, sounding, ppq, None, [tuple(i) for i in args.idea]))
    else:
        assert args.db.is_file(), f"canonical.db not found at {args.db}; the DBs live in the main checkout's corpus/"
        unknown: list[str] = [f for f in args.fugue if f not in _IDEAS]
        assert not unknown, f"--fugue {unknown}: not in _IDEAS; choose from {sorted(_IDEAS)}"
        db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
        for key in args.fugue:
            bwv, ordinal = key.split("/")
            rows = [r for r in db.execute(_MOVEMENT_SQL, (bwv,)) if r[1] == int(ordinal)]
            assert rows, f"BWV {key}: no preferred movement"
            movement, _, _, ppq = rows[0]
            sources.append((f"{key} (movement {movement})", movement_grid(db, movement), _notes(db, movement, ppq),
                            ppq, *_IDEAS[key]))
    print(f"# Toccata fugues: what varies on restatement (resemble: mean >= {_RESEMBLE}, floor {_FLOOR})")
    for label, grid, sounding, ppq, last_bar, ideas in sources:
        top, bottom = _lines(sounding)
        lines: dict[str, list[Entry]] = {"TOP": top, "BOTTOM": bottom}
        print(f"\n## {label}")
        for letter, side, start, end in ideas:
            t: Template = _cut(lines[side], grid, start=start, end=end, ppq=ppq, name=f"{letter} {side} {start}-{end}",
                               letter=letter)
            _report_idea(t, lines, grid, ppq, last_bar or 10 ** 6, totals)
    print("\n## all non-uniform ideas pooled: " + ", ".join(f"{k} {totals[k]}" for k in
                                                           ("IDENTICAL", "PITCH-VARIED", "RHYTHM-VARIED", "BOTH-VARIED")))


if __name__ == "__main__":
    main()
