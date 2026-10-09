"""Mine the FIGURE PLAN table -- how the right hand restates its figure, bar by bar -- from a keyboard corpus.

    python tools/mine_keyboard_texture.py [--db corpus/scarlatti.db] [--out data/mined/scarlatti_binary/figure_plan.yaml]
    python tools/mine_keyboard_texture.py --contrast [--bach corpus/canonical.db]

Reads each movement's UPPER staff (the actuator of the higher mean pitch), the top note of each onset, grouped by
notated bar -- and the lower staff's bottom note, for the left hand's bar rhythms -- and writes per metre the table `planner.figure_plan_load` reads (`analysis.keyboard_texture`; design
`docs/Tier3_Design/scarlatti_genre.md` S2.7, S4 G3). A movement whose metre changes is skipped (its bars are not one
length). `--contrast` prints the same tiers for Bach's two-part inventions and WTC preludes instead (the S2.7 contrast).
"""
from __future__ import annotations

import argparse
import sqlite3
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.io.corpus_provenance import stamp_of, to_json
from analysis.keyboard_texture import Figure, RESTATED
from analysis.keyboard_texture_table import (
    LowerPartBars, MovementFigures, figure_table, lower_part_bars, lower_part_table, movement_figures,
)

_REPO: Path = Path(__file__).resolve().parent.parent
_HEADER: str = (
    "# The figure plan: how the right hand restates its figure bar by bar, measured per metre.\n"
    "# Written by tools/mine_keyboard_texture.py (scarlatti_genre.md S2.7); never hand-edited. Read by\n"
    "# planner/figure_plan_load. Shifts in diatonic steps; cells in whole-note units, commonest first.\n")
_WTC_PRELUDES: tuple[int, int] = (846, 893)


def _staff_bars(conn: sqlite3.Connection, movement: int, den: int, *, upper: bool) -> dict[int, Figure]:
    """The upper staff's top note (or the lower staff's bottom note) per onset, by notated bar, offsets in whole notes
    from the bar line. The staff is the actuator of the higher (lower) mean pitch."""
    acts = conn.execute(
        "select a.ID, avg(n.midiNote) from tActuator a join tNote n on n.actuator = a.ID left join tNoteJunk j "
        "on j.note = n.ID where a.movement = ? and j.note is null group by a.ID", (movement,)).fetchall()
    staff: int = (max if upper else min)(acts, key=lambda r: r[1])[0]
    rows = conn.execute(
        f"select n.bar, n.beat, {'max' if upper else 'min'}(n.midiNote) from tNote n left join tNoteJunk j "
        "on j.note = n.ID where n.actuator = ? and j.note is null and n.bar is not null group by n.onset_tick "
        "order by n.onset_tick", (staff,)).fetchall()
    bars: dict[int, list[tuple[Fraction, int]]] = defaultdict(list)
    for bar, beat, midi in rows:
        bars[int(bar)].append(((Fraction(beat).limit_denominator(96) - 1) / den, int(midi)))
    return {b: tuple(f) for b, f in bars.items()}


def _movements(conn: sqlite3.Connection, where: str,
               ) -> dict[tuple[int, int], list[tuple[MovementFigures, LowerPartBars]]]:
    """Every selected movement of a single metre, both hands read, by metre."""
    out: dict[tuple[int, int], list[tuple[MovementFigures, LowerPartBars]]] = defaultdict(list)
    for movement, num, den in conn.execute(
            "select m.ID, m.time_num, m.time_den from tMovement m join tFile f on f.ID = m.file "
            f"join tWork w on w.ID = f.work where {where}").fetchall():
        changes: int = conn.execute("select count(*) from tMovementMetre where movement = ? and (num, den) <> (?, ?)",
                                    (movement, num, den)).fetchone()[0]
        if changes:
            continue
        bar: Fraction = Fraction(num, den)
        out[(num, den)].append((
            movement_figures(bars=_staff_bars(conn, movement, den, upper=True), bar_length=bar),
            lower_part_bars(bars=_staff_bars(conn, movement, den, upper=False), bar_length=bar)))
    return out


def _contrast(db: str) -> None:
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    lo, hi = _WTC_PRELUDES
    for name, where in (
            ("inventions", "m.preferred = 1 and w.genre = 'invention' and w.catalog_number not like '%a'"),
            ("WTC preludes", f"m.preferred = 1 and m.ordinal = 1 and w.genre = 'prelude-and-fugue' and "
                             f"cast(w.catalog_number as int) between {lo} and {hi}")):
        tiers: Counter[str] = Counter(t for ms in _movements(conn, where).values() for m, _lh in ms for t in m.tiers)
        n: int = sum(tiers.values())
        restated: int = sum(tiers[t] for t in RESTATED)
        print(f"{name}: {n} bar pairs, restated {restated / n:.1%}, "
              + ", ".join(f"{t} {tiers[t] / n:.1%}" for t in (*RESTATED, "rhythm", "new")))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", default=str(_REPO / "corpus" / "scarlatti.db"))
    parser.add_argument("--out", default=str(_REPO / "data" / "mined" / "scarlatti_binary" / "figure_plan.yaml"))
    parser.add_argument("--contrast", action="store_true")
    parser.add_argument("--bach", default=str(_REPO / "corpus" / "canonical.db"))
    args = parser.parse_args()
    if args.contrast:
        _contrast(args.bach)
        return
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    by_metre = _movements(conn, "1 = 1")
    table: dict[str, object] = {
        "corpus_stamp": to_json(stamp_of(conn, args.db)),
        "metres": {f"{num}/{den}": {**figure_table([m for m, _lh in ms]),
                                     "lower_part": lower_part_table([lh for _m, lh in ms])}
                   for (num, den), ms in sorted(by_metre.items())},
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(_HEADER + yaml.safe_dump(table, sort_keys=False, default_flow_style=None, width=118),
                   encoding="utf-8", newline="\n")
    print(f"wrote {out}: " + ", ".join(f"{k} {v['movements']}" for k, v in table["metres"].items()))


if __name__ == "__main__":
    main()
