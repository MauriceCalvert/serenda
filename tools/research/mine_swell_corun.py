"""mine_swell_corun -- what each mined SWELL is made of, for A3b's co-runner (A3b.0, the measurement commit).

    .venv\\Scripts\\python.exe tools\\research\\mine_swell_corun.py --db D:\\projects\\serenda\\corpus\\canonical.db

Design: `output/nvoice_parts/a3b/design.md` revision 3 (s/nvoice-parts), S0.2 and S6.1. Stages
`data/mined/motion_preludes/swell_corun.yaml`: per member of `data/mined/motion_preludes/break_grammar.yaml` that draws
a swell, read on canonical.db (read-only) by catalogue number and movement ordinal 1 (the grammar's movement ids
predate the corpus rebuild), over the grammar's own swell window.

THE RULES, stated before the first run:
- STREAMS are actuators. The SECOND is the stream whose attacks per bar rise most from the 4 bars before the window
  into the window (the part that joins the swell); the FIGURE is the other stream with the most window attacks, a
  tie going to the opening's (bars 1-4) busiest. KNOWN LIMIT (ruled 2026-10-02): on BWV 821 it reads a1 the figure,
  while the opening's head returns in a2 at b10 -- a rule right on all six members waits for a mined cell of each.
- MECHANISM, tested in this order: `ornament` -- some window stream has gaps off the running grid (not a multiple of a
  16th or a triplet 16th) in at least `ORNAMENT_SHARE` of its gaps (trills); `figure_fill` -- the second's modal gap is
  at least twice the figure's (it runs a slower value); `co_run` -- the figure and the second each attack at least half
  the running grid in `CORUN_MIN_BARS` or more window bars; else `none`.
- The running grid unit is the figure's modal gap. A bar's CLASS (co_run only): `B` where shared/union >= `B_SHARE`,
  else the part with more attacks runs -- `C` the second, `F` the figure (a tie to the figure).
- TRAVEL is a stream's mean MIDI in the window's last bar minus its first. RELATION is `with` where the figure's
  travel is at least `HOLD_SEMITONES` in magnitude and of the second's sign, else `against`; SIGN is the second's.
- SECOND SHAPE (A3b.3, design revision 5 S1 item 1; co_run only): `second_steps` is the second's share of moves of
  one or two semitones between its consecutive window attacks (top notes); `line` where it is at least
  `LINE_STEP_SHARE`, else `outline` (the second arpeggiates the bar's chord). Measured before the cut was set:
  821 .76, 863 .53, 868 .75 against 860 .20 on these windows and streams (the hand-read windows give .93, .61, .75,
  .20: `output/nvoice_parts/a3b/scratch/bach_corun_relation.out`).
"""
from __future__ import annotations

import sqlite3
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
GRAMMAR = REPO / "data" / "mined" / "motion_preludes" / "break_grammar.yaml"
OUT = REPO / "data" / "mined" / "motion_preludes" / "swell_corun.yaml"
ORNAMENT_SHARE, B_SHARE, HOLD_SEMITONES, CORUN_MIN_BARS, BEFORE_BARS = Fraction(1, 4), 0.75, 2.0, 2, 4
# GRID_LCM: a 16th (1/16) and a triplet 16th (1/24) both divide 1/48. LINE_STEP_SHARE: the second shape's cut (module
# docstring; authored, mid-gap between Bach's .20 and .53). STEP_SEMITONES: a step's largest size.
GRID_LCM, LINE_STEP_SHARE, STEP_SEMITONES = 48, 0.35, 2
Bars = dict[int, dict[int, list[tuple[Fraction, int]]]]     # bar -> stream -> [(offset in the bar, midi)]


def swell_windows(path: Path = GRAMMAR) -> dict[str, tuple[int, int]]:
    """Catalogue number -> the swell window (first, last bar) of every grammar member that draws a swell."""
    rows = yaml.safe_load(path.read_text(encoding="utf-8"))["preludes"]
    assert isinstance(rows, dict) and rows, f"{path}: no `preludes` rows"
    out = {name.split()[1]: tuple(e["bars"]) for name, row in rows.items() for e in row["events"] if e["kind"] == "swell"}
    assert out and all(len(w) == 2 and w[0] <= w[1] for w in out.values()), f"{path}: malformed swell windows {out}"
    return out


def read_bars(conn: sqlite3.Connection, catalog: str) -> tuple[int, Fraction, Bars]:
    """(movement id, bar length in whole notes, the notes by bar and stream) of BWV *catalog*'s first movement."""
    mov, title, num, den = conn.execute("select ID, movement_title, time_num, time_den from vMovement where catalog='BWV'"
                                        " and catalog_number=? and ordinal=1", (catalog,)).fetchone()
    assert "lud" in title.lower(), f"BWV {catalog} movement 1 is {title!r}, not a prelude"
    bars: Bars = defaultdict(lambda: defaultdict(list))
    rows = conn.execute("select actuator_ordinal, midiNote, Offset, bar from vNoteStrict where movement=? and "
                        "junk_reason is null", (mov,)).fetchall()
    starts = {b: min(Fraction(o).limit_denominator(4800) for _a, _m, o, bb in rows if bb == b) for _a, _m, _o, b in rows}
    for act, midi, off, bar in rows:
        bars[bar][act].append((Fraction(off).limit_denominator(4800) - starts[bar], midi))
    return mov, Fraction(num, den), bars


def attacks(notes: list[tuple[Fraction, int]]) -> list[tuple[Fraction, int]]:
    """One (offset, top midi) per distinct onset."""
    top: dict[Fraction, int] = {}
    for o, m in notes:
        top[o] = max(m, top.get(o, m))
    return sorted(top.items())


def gaps(bars: Bars, act: int, window: range) -> list[Fraction]:
    return [b - a for bar in window for (a, _), (b, _) in zip(attacks(bars[bar][act]), attacks(bars[bar][act])[1:])]


def centre(bars: Bars, act: int, bar: int) -> float:
    ms = [m for _o, m in bars[bar][act]]
    return sum(ms) / len(ms) if ms else float("nan")


def streams(bars: Bars, window: range) -> tuple[int, int]:
    """(figure, second) by the module's stream rule."""
    acts = sorted({a for bar in window for a in bars[bar]})
    per = lambda a, bb: sum(len(attacks(bars[b][a])) for b in bb) / len(bb)  # noqa: E731
    before = range(max(1, window[0] - BEFORE_BARS), window[0])
    second = max(acts, key=lambda a: (per(a, window) - per(a, before), -a))
    opening = Counter({a: per(a, range(1, 5)) for a in acts})
    figure = max((a for a in acts if a != second), key=lambda a: (per(a, window), opening[a], -a))
    return figure, second


def mechanism(bars: Bars, window: range, figure: int, second: int, slots: int) -> str:
    """The swell's mechanism, tested ornament -> figure_fill -> co_run (module docstring)."""
    for act in sorted({a for bar in window for a in bars[bar]}):
        g = gaps(bars, act, window)
        if g and sum((x * GRID_LCM).denominator != 1 for x in g) >= ORNAMENT_SHARE * len(g):
            return "ornament"
    fig_mode, sec_mode = (Counter(gaps(bars, a, window)).most_common(1)[0][0] for a in (figure, second))
    if sec_mode >= 2 * fig_mode:
        return "figure_fill"
    both = sum(min(len(attacks(bars[b][figure])), len(attacks(bars[b][second]))) * 2 >= slots for b in window)
    return "co_run" if both >= CORUN_MIN_BARS else "none"


def bar_class(bars: Bars, bar: int, figure: int, second: int) -> tuple[str, float]:
    f, s = ({o for o, _m in attacks(bars[bar][a])} for a in (figure, second))
    share = len(f & s) / len(f | s)
    return ("B" if share >= B_SHARE else "C" if len(s) > len(f) else "F"), round(share, 2)


def second_steps(bars: Bars, window: range, second: int) -> float:
    """The second's step share over the window's consecutive attacks (module docstring, SECOND SHAPE)."""
    tops = [m for bar in window for _o, m in attacks(bars[bar][second])]
    assert len(tops) > 1, f"the second stream {second} attacks fewer than twice in bars {window[0]}-{window[-1]}"
    return round(sum(1 <= abs(b - a) <= STEP_SEMITONES for a, b in zip(tops, tops[1:])) / (len(tops) - 1), 2)


def member(conn: sqlite3.Connection, catalog: str, first: int, last: int) -> dict[str, object]:
    mov, bar_len, bars = read_bars(conn, catalog)
    window = range(first, last + 1)
    figure, second = streams(bars, window)
    unit = Counter(gaps(bars, figure, window)).most_common(1)[0][0]
    row: dict[str, object] = {"movement": mov, "window": [first, last], "figure_stream": figure,
                              "second_stream": second, "running_unit": str(unit),
                              "mechanism": mechanism(bars, window, figure, second, int(bar_len / unit))}
    if row["mechanism"] != "co_run":
        return row
    travel = {a: round(centre(bars, a, last) - centre(bars, a, first), 1) for a in (figure, second)}
    classes = [bar_class(bars, b, figure, second) for b in window]
    holds = abs(travel[figure]) < HOLD_SEMITONES
    row.update(bar_classes="".join(c for c, _s in classes), shared_union=[s for _c, s in classes],
               relation="against" if holds or (travel[figure] > 0) != (travel[second] > 0) else "with",
               sign=1 if travel[second] > 0 else -1, second_travel=travel[second], figure_travel=travel[figure])
    row.update(second_steps=(steps := second_steps(bars, window, second)),
               second_shape="line" if steps >= LINE_STEP_SHARE else "outline")
    return row


def main(argv: list[str]) -> int:
    db = Path(argv[argv.index("--db") + 1])
    assert db.is_file(), f"--db {db}: no such file (canonical.db lives in the main checkout's corpus/)"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    members = {f"BWV {cat}": member(conn, cat, *w) for cat, w in sorted(swell_windows().items())}
    OUT.write_text("# swell_corun.yaml -- A3b.0, written by tools/research/mine_swell_corun.py (its docstring holds the rules)\n"
                   + yaml.safe_dump({"schema": "swell_corun/1", "provenance": {
                       "tool": "tools/research/mine_swell_corun.py", "db": "canonical.db (read-only, vNoteStrict, vMovement)",
                       "grammar": "data/mined/motion_preludes/break_grammar.yaml"}, "members": members},
                       sort_keys=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
