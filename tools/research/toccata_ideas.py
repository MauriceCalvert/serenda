# lawcheck: M008 an analysis/reporting CLI -- a flat list of independent measurements printed as
# one report; cutting it at a statement count would scatter them away from the report.

"""A toccata fugue (default BWV 911/2): where its ideas, a subject and a countersubject, are woven through the outer lines.

    .venv\\Scripts\\python.exe tools\\research\\toccata_ideas.py [--bwv 911] [--ordinal 2]
                                                          [--idea S TOP 1.2.5 2.1.5] [--idea C TOP 4.1 5.4.75] ...
                                                          [--rhythm 0.85] [--pitch 0.6] [--db <canonical.db>]
    .venv\\Scripts\\python.exe tools\\research\\toccata_ideas.py --note <ours.note> --idea S TOP 1.1 1.4.5 --idea C TOP 2.1 2.4.5
                                                       (one of OUR 4/4 .note files; its cuts given outright)

The operator's reading (2026-10-08): *"the first 8 notes are the subject. the cs starts with g4 in bar 4 to the end
of bar 5. from then on, it's eternal weaving of those 2 ideas"*, and *"lh in bars 12 and 13 are a variation on
the subject"*. An exact matcher (`toccata_fragments.py`) finds the literal restatements; a variation keeps the
rhythm and most of the shape and changes an interval or two, so this tool matches APPROXIMATELY against two
TEMPLATES cut from the movement itself:

  * each template (`--idea LETTER LINE START END`, repeatable) is the TOP or BOTTOM line's strikes between two
    bar.beat positions (inclusive), by default S TOP 1.2.5-2.1.5 (911's subject, its eight notes) and C TOP
    4.1-5.4.75 (its countersubject: the dotted cell twice, then the 16th run); a sub-cell such as the subject's
    middle five notes (1.3-1.4.5) can be traced too;
  * the template slides over the TOP and the BOTTOM line (`toccata_fragments._lines`); at each start the next
    n strikes are compared entry by entry: the share of equal inter-onset intervals (RHYTHM), the share of equal
    signed step classes (PITCH: R repeat, S step, 3 third, 5 fourth/fifth, W wider) and the share of equal
    directions (CONTOUR);
  * a hit is EXACT (pitch 1.0, rhythm 1.0), a VARIANT (pitch >= `--pitch`, rhythm >= `--rhythm`) or RHYTHMIC
    (rhythm >= `--rhythm` alone, pitch below): the last names a place the ear may hear as a variation that keeps
    the rhythm and not the intervals, for the operator to judge. Overlapping hits of one idea in one line keep
    the better-scoring start.

Printed: every hit by bar with its scores and, for a variant, the intervals it plays; then the WEAVE MAP, one row
per bar, the ideas sounding in the top and bottom lines (S subject, C countersubject; lower case for a variant,
in brackets for a rhythmic hit); and the coverage, bars with any hit over bars in all. Exit code 0 always.
"""
from __future__ import annotations

import argparse
import sqlite3
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from analysis.io.canonical_grid import MovementGrid, movement_grid
from analysis.io.corpus_reader import pitch_name
from toccata_fragments import _GRAIN_PER_WHOLE, _MOVEMENT_SQL, Entry, _lines, _notes, _step_class, note_source
from toccata_t1_study import _DB

_CLASS_NAMES: dict[int, str] = {0: "R", 1: "S", 2: "3", 3: "5", 4: "W"}


@dataclass(frozen=True)
class Template:
    name: str
    letter: str
    classes: tuple[int, ...]       # signed step classes between consecutive strikes
    rhythm: tuple[Fraction, ...]   # inter-onset intervals in 32nds

    @property
    def length(self) -> int:
        return len(self.classes) + 1


@dataclass(frozen=True)
class Hit:
    template: Template
    line: str
    start: int
    bar: int
    beat: Fraction
    end_bar: int                   # the bar the last matched strike falls in
    pitch: int
    rhythm: float
    classes: float
    contour: float
    played: tuple[int, ...]
    grade: str                     # EXACT, VARIANT or RHYTHMIC


def _grade(rhythm: float, classes: float, pitch_min: float) -> str:
    if rhythm == 1.0 and classes == 1.0:
        return "EXACT"
    return "VARIANT" if classes >= pitch_min else "RHYTHMIC"


def _position(text: str) -> tuple[int, Fraction]:
    """'bar.beat' as (bar, beat); the beat may carry a fraction, '2.2.5' is bar 2 beat 2.5."""
    bar, _, beat = text.partition(".")
    assert bar.isdigit() and beat, f"position {text!r} must read bar.beat, e.g. 1.2.5"
    return int(bar), Fraction(beat)


def _chosen(line: list[Entry], grid: MovementGrid, *, start: str, end: str, name: str) -> list[Entry]:
    """The line's strikes between two bar.beat positions, inclusive: the notes a template is cut from."""
    lo, hi = _position(start), _position(end)
    chosen: list[Entry] = [e for e in line if lo <= grid.bar_beat(onset_tick=e.tick) <= hi]
    assert len(chosen) >= 3, f"{name}: fewer than 3 strikes between {start} and {end}; check the positions"
    return chosen


def _cut(line: list[Entry], grid: MovementGrid, *, start: str, end: str, ppq: int, name: str,
         letter: str) -> Template:
    """The template: the line's strikes between two bar.beat positions, inclusive."""
    chosen: list[Entry] = _chosen(line, grid, start=start, end=end, name=name)
    grain: Fraction = Fraction(ppq * 4, _GRAIN_PER_WHOLE)
    return Template(name=name, letter=letter,
                    classes=tuple(_step_class(b.pitch - a.pitch) for a, b in zip(chosen, chosen[1:])),
                    rhythm=tuple(Fraction(b.tick - a.tick) / grain for a, b in zip(chosen, chosen[1:])))


def _share(a: tuple, b: tuple) -> float:
    return sum(1 for x, y in zip(a, b) if x == y) / len(a)


def _sign(c: int) -> int:
    return (c > 0) - (c < 0)


def _scan(t: Template, line: list[Entry], name: str, grid: MovementGrid, *, ppq: int, rhythm_min: float,
          pitch_min: float) -> list[Hit]:
    """Every start whose next strikes match the template well enough, best start kept where hits overlap."""
    grain: Fraction = Fraction(ppq * 4, _GRAIN_PER_WHOLE)
    hits: list[Hit] = []
    for s in range(len(line) - t.length + 1):
        window: list[Entry] = line[s:s + t.length]
        classes: tuple[int, ...] = tuple(_step_class(b.pitch - a.pitch) for a, b in zip(window, window[1:]))
        rhythm: tuple[Fraction, ...] = tuple(Fraction(b.tick - a.tick) / grain for a, b in zip(window, window[1:]))
        r: float = _share(t.rhythm, rhythm)
        if r < rhythm_min:
            continue
        bar, beat = grid.bar_beat(onset_tick=window[0].tick)
        c: float = _share(t.classes, classes)
        hits.append(Hit(template=t, line=name, start=s, bar=bar, beat=beat,
                        end_bar=grid.bar_beat(onset_tick=window[-1].tick)[0], pitch=window[0].pitch, rhythm=r,
                        classes=c, contour=_share(tuple(map(_sign, t.classes)), tuple(map(_sign, classes))),
                        played=classes, grade=_grade(r, c, pitch_min)))
    return _thin(hits, t.length)


def _thin(hits: list[Hit], length: int) -> list[Hit]:
    """Of overlapping hits keep the best: exact over variant over rhythmic, then the higher pitch score."""
    order: dict[str, int] = {"EXACT": 2, "VARIANT": 1, "RHYTHMIC": 0}
    rank = (lambda h: (order[h.grade], h.classes, h.rhythm))
    kept: list[Hit] = []
    for h in sorted(hits, key=rank, reverse=True):
        if all(abs(h.start - k.start) >= length for k in kept):
            kept.append(h)
    return sorted(kept, key=lambda h: h.start)


def _classes_text(classes: tuple[int, ...]) -> str:
    return " ".join(("" if c == 0 else "+" if c > 0 else "-") + _CLASS_NAMES[abs(c)] for c in classes)


def _mark(h: Hit) -> str:
    letter: str = h.template.letter
    return letter if h.grade == "EXACT" else letter.lower() if h.grade == "VARIANT" else f"({letter.lower()})"


def _print_hits(hits: list[Hit]) -> None:
    print("| idea | line | grade | at | rhythm | pitch | contour | plays |")
    print("|---|---|---|---|---|---|---|---|")
    for h in sorted(hits, key=lambda h: (h.bar, h.beat, h.line)):
        plays: str = "" if h.grade == "EXACT" else f"`{_classes_text(h.played)}`"
        print(f"| {h.template.letter} | {h.line} | {h.grade} | {h.bar}.{float(h.beat):g}:{pitch_name(h.pitch)} | "
              f"{h.rhythm:.2f} | {h.classes:.2f} | {h.contour:.2f} | {plays} |")


def _print_map(hits: list[Hit], bars: int, *, last_bar: int) -> None:
    """One row per bar: the ideas sounding in each line, a hit counted on every bar it spans. Coverage is counted
    over bars 1..last_bar (the fugue, where a close follows it in the stored movement), twice: by EXACT and VARIANT
    hits alone, then with RHYTHMIC hits too, which a plain run of even notes matches almost anywhere."""
    cells: dict[tuple[int, str], list[str]] = {}
    strong: set[int] = set()
    for h in hits:
        for bar in range(h.bar, min(h.end_bar, bars) + 1):
            cells.setdefault((bar, h.line), []).append(_mark(h))
            if h.grade != "RHYTHMIC":
                strong.add(bar)
    exact: int = len({bar for bar in strong if bar <= last_bar})
    loose: int = len({bar for bar, _ in cells if bar <= last_bar})
    print(f"\n### weave map: of bars 1-{last_bar}, {exact} ({100 * exact / last_bar:.0f}%) carry an idea exactly or "
          f"as a variant in an outer line, {loose} ({100 * loose / last_bar:.0f}%) counting rhythm-only hits")
    print("| bar | top | bottom |")
    print("|---|---|---|")
    for bar in range(1, bars + 1):
        top: str = " ".join(cells.get((bar, "TOP"), [])) or "."
        bottom: str = " ".join(cells.get((bar, "BOTTOM"), [])) or "."
        print(f"| {bar} | {top} | {bottom} |")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--bwv", default="911")
    parser.add_argument("--ordinal", type=int, default=2, help="the stored movement to read (default 2, the fugue)")
    parser.add_argument("--idea", nargs=4, action="append", metavar=("LETTER", "LINE", "START", "END"),
                        help="an idea to trace: its one-letter mark, TOP or BOTTOM, and the bar.beat span (inclusive) "
                             "it is cut from; repeatable; default S TOP 1.2.5 2.1.5 and C TOP 4.1 5.4.75 (911)")
    parser.add_argument("--rhythm", type=float, default=0.85, help="least share of equal inter-onset intervals")
    parser.add_argument("--pitch", type=float, default=0.6, help="least share of equal step classes for a VARIANT")
    parser.add_argument("--last-bar", type=int, help="the fugue's last bar, where a close follows it (default: all)")
    parser.add_argument("--db", type=Path, default=_DB)
    parser.add_argument("--note", type=Path, default=None, help="one of OUR 4/4 .note files instead of the corpus "
                        "(its --idea cuts given outright)")
    args = parser.parse_args()
    ideas: list[list[str]] = args.idea or [["S", "TOP", "1.2.5", "2.1.5"], ["C", "TOP", "4.1", "5.4.75"]]
    assert not args.note or args.idea, "--note needs its own --idea cuts; the default cuts are 911's"
    assert all(len(i[0]) == 1 and i[0].isupper() for i in ideas), f"--idea LETTER must be one capital letter: {ideas}"
    assert all(i[1] in ("TOP", "BOTTOM") for i in ideas), f"--idea LINE must be TOP or BOTTOM: {ideas}"
    if args.note:
        grid, sounding, ppq = note_source(args.note)
        movement, notes = args.note.name, len(sounding)
    else:
        assert args.db.is_file(), f"canonical.db not found at {args.db}; the DBs live in the main checkout's corpus/"
        db = sqlite3.connect(f"file:{args.db.as_posix()}?mode=ro", uri=True)
        rows = [r for r in db.execute(_MOVEMENT_SQL, (args.bwv,)) if r[1] == args.ordinal]
        assert rows, f"BWV {args.bwv} ordinal {args.ordinal}: no preferred movement in {args.db}"
        movement, _, notes, ppq = rows[0]
        grid, sounding = movement_grid(db, movement), _notes(db, movement, ppq)
    top, bottom = _lines(sounding)
    bars: int = grid.bar_beat(onset_tick=max(e.tick for e in top))[0]
    lines: dict[str, list[Entry]] = {"TOP": top, "BOTTOM": bottom}
    templates: list[Template] = [_cut(lines[side], grid, start=start, end=end, ppq=ppq,
                                      name=f"{letter} {side} {start}-{end}", letter=letter)
                                 for letter, side, start, end in ideas]
    label: str = "ours" if args.note else f"BWV {args.bwv}/{args.ordinal}"
    print(f"# {label}: the ideas woven (movement {movement}, {notes} notes, {bars} bars; "
          f"rhythm >= {args.rhythm}, pitch >= {args.pitch})")
    for t in templates:
        print(f"- {t.name}: {t.length} strikes, `{_classes_text(t.classes)}`, "
              f"rhythm `{' '.join(str(r) for r in t.rhythm)}`")
    hits: list[Hit] = [h for t in templates for name, line in (("TOP", top), ("BOTTOM", bottom))
                       for h in _scan(t, line, name, grid, ppq=ppq, rhythm_min=args.rhythm, pitch_min=args.pitch)]
    for grade in ("EXACT", "VARIANT", "RHYTHMIC"):
        count = {t.letter: sum(1 for h in hits if h.grade == grade and h.template is t) for t in templates}
        print(f"- {grade}: " + ", ".join(f"{k} {v}" for k, v in count.items()))
    print()
    _print_hits(hits)
    assert args.last_bar is None or 1 <= args.last_bar <= bars, f"--last-bar {args.last_bar} must be 1..{bars}"
    _print_map(hits, bars, last_bar=args.last_bar or bars)


if __name__ == "__main__":
    main()
