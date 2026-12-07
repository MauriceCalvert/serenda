"""Mine the FIGURE PLAN table -- how the right hand restates its figure, bar by bar -- and the GRIP table -- where and
how each hand chords -- from a keyboard corpus.

    python tools/research/mine_keyboard_texture.py [--db corpus/scarlatti.db] [--out data/mined/scarlatti_binary/figure_plan.yaml]
                                          [--grips-out data/mined/scarlatti_binary/grip_plan.yaml]
    python tools/research/mine_keyboard_texture.py --contrast [--bach corpus/canonical.db]

Reads each movement's UPPER staff (the actuator of the higher mean pitch), the top note of each onset, grouped by
notated bar -- and the lower staff's bottom note, for the left hand's bar rhythms -- and writes per metre the table
`planner.figure_plan_load` reads (`analysis.keyboard_texture`; design `docs/Tier3_Design/scarlatti_genre.md` S2.7, S4
G3). In the same run it reads every pitch of both staves and writes the grip table (`analysis.keyboard_grips_table`;
`docs/Tier3_Design/scarlatti_grips/design.md` S6.3, `scarlatti_genre.md` S2.8) for the metres whose grip eligibility
is measured, asserting that every figure-plan cell of such a metre has its `subsets` entry. A movement whose metre
changes is skipped (its bars are not one length). `--contrast` prints the same tiers for Bach's two-part inventions
and WTC preludes instead (the S2.7 contrast).
"""
from __future__ import annotations

import argparse
import sqlite3
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from typing import Callable

import yaml

from analysis.io.corpus_provenance import stamp_of, to_json
from analysis.keyboard_grips import HandGrips, StaffOnsets, staff_grips
from analysis.keyboard_grips_shape import Label
from analysis.keyboard_grips_table import assert_covers, grip_table
from analysis.keyboard_texture import Figure, RESTATED
from analysis.keyboard_texture_table import (
    LowerPartBars, MovementFigures, figure_table, lower_part_bars, lower_part_table, movement_figures,
)
from playability.playability_body_reach import ruled_hand_span

_REPO: Path = Path(__file__).resolve().parents[2]
_MINED: Path = _REPO / "data" / "mined" / "scarlatti_binary"
_HEADER: str = (
    "# The figure plan: how the right hand restates its figure bar by bar, measured per metre.\n"
    "# Written by tools/research/mine_keyboard_texture.py (scarlatti_genre.md S2.7); never hand-edited. Read by\n"
    "# planner/figure_plan_load. Shifts in diatonic steps; cells in whole-note units, commonest first.\n")
_GRIPS_HEADER: str = (
    "# The grip plan: where and how each hand chords (lockstep grips), measured per metre.\n"
    "# Written by tools/research/mine_keyboard_texture.py (scarlatti_genre.md S2.8; scarlatti_grips/design.md S6.3); never\n"
    "# hand-edited. Rows are anonymous, one per chord-using sonata (rate >= 0.05 per eligible onset in that\n"
    "# hand, ruling R3).\n")
_WTC_PRELUDES: tuple[int, int] = (846, 893)
# The metres whose grip eligibility is measured, (grid, shortest value): 3/8 chords on the 8th grid, on 8th-or-longer
# values (W1-07 a-b, W1-02 b).
_GRIP_METRES: dict[tuple[int, int], tuple[Fraction, Fraction]] = {
    metre: (Fraction(1, 8), Fraction(1, 8)) for metre in ((2, 2), (3, 8), (4, 4), (6, 8))
}


def _staff(conn: sqlite3.Connection, movement: int, upper: bool) -> int:
    """The movement's upper (lower) staff: the actuator of the higher (lower) mean pitch."""
    acts = conn.execute(
        "select a.ID, avg(n.midiNote) from tActuator a join tNote n on n.actuator = a.ID left join tNoteJunk j "
        "on j.note = n.ID where a.movement = ? and j.note is null group by a.ID", (movement,)).fetchall()
    return (max if upper else min)(acts, key=lambda r: r[1])[0]


def _staff_bars(conn: sqlite3.Connection, movement: int, den: int, *, upper: bool) -> dict[int, Figure]:
    """The upper staff's top note (or the lower staff's bottom note) per onset, by notated bar, offsets in whole notes
    from the bar line."""
    rows = conn.execute(
        f"select n.bar, n.beat, {'max' if upper else 'min'}(n.midiNote) from tNote n left join tNoteJunk j "
        "on j.note = n.ID where n.actuator = ? and j.note is null and n.bar is not null group by n.onset_tick "
        "order by n.onset_tick", (_staff(conn, movement, upper),)).fetchall()
    bars: dict[int, list[tuple[Fraction, int]]] = defaultdict(list)
    for bar, beat, midi in rows:
        bars[int(bar)].append(((Fraction(beat).limit_denominator(96) - 1) / den, int(midi)))
    return {b: tuple(f) for b, f in bars.items()}


def _staff_onsets(conn: sqlite3.Connection, movement: int, den: int, *, upper: bool) -> StaffOnsets:
    """Every pitch of the staff per onset tick -- (bar, offset in the bar, {pitch: release tick}) -- gate > 0: the
    zero-gate duplicates (each twins a sounding row of its pitch, W1-10..13) are dropped."""
    out: StaffOnsets = {}
    for tick, release, midi, bar, beat in conn.execute(
            "select n.onset_tick, n.release_tick, n.midiNote, n.bar, n.beat from tNote n left join tNoteJunk j "
            "on j.note = n.ID where n.actuator = ? and j.note is null and n.bar is not null and "
            "n.release_tick > n.onset_tick", (_staff(conn, movement, upper),)):
        pitches: dict[int, int] = out.setdefault(
            int(tick), (int(bar), (Fraction(beat).limit_denominator(96) - 1) / den, {}))[2]
        pitches[int(midi)] = max(pitches.get(int(midi), 0), int(release))
    return out


def _sounding(onsets: StaffOnsets) -> Callable[[int], bool]:
    """Does the staff sound at a tick: a note struck at or before it and released after it?"""
    spans: list[tuple[int, int]] = [(t, max(p.values())) for t, (_b, _o, p) in onsets.items()]
    return lambda tick: any(on <= tick < off for on, off in spans)


def _single_metre(conn: sqlite3.Connection, where: str) -> list[tuple[int, int, int]]:
    """(movement, num, den) of every selected movement whose metre never changes."""
    return [(movement, num, den) for movement, num, den in conn.execute(
        "select m.ID, m.time_num, m.time_den from tMovement m join tFile f on f.ID = m.file "
        f"join tWork w on w.ID = f.work where {where}").fetchall()
            if not conn.execute("select count(*) from tMovementMetre where movement = ? and (num, den) <> (?, ?)",
                                (movement, num, den)).fetchone()[0]]


def _movements(conn: sqlite3.Connection, where: str,
               ) -> dict[tuple[int, int], list[tuple[MovementFigures, LowerPartBars]]]:
    """Every selected movement of a single metre, both hands read, by metre."""
    out: dict[tuple[int, int], list[tuple[MovementFigures, LowerPartBars]]] = defaultdict(list)
    for movement, num, den in _single_metre(conn, where):
        bar: Fraction = Fraction(num, den)
        out[(num, den)].append((
            movement_figures(bars=_staff_bars(conn, movement, den, upper=True), bar_length=bar),
            lower_part_bars(bars=_staff_bars(conn, movement, den, upper=False), bar_length=bar)))
    return out


def _grip_movements(conn: sqlite3.Connection) -> dict[tuple[int, int], list[tuple[HandGrips, HandGrips]]]:
    """Every single-metre movement of a grip metre, both staves' grip facts, by metre."""
    out: dict[tuple[int, int], list[tuple[HandGrips, HandGrips]]] = defaultdict(list)
    for movement, num, den in (m for m in _single_metre(conn, "1 = 1") if (m[1], m[2]) in _GRIP_METRES):
        grid, shortest = _GRIP_METRES[(num, den)]
        upper, lower = (_staff_onsets(conn, movement, den, upper=u) for u in (True, False))
        labels: tuple[Label, ...] = tuple(Label(at_tick=int(t), root_pc=int(r), bass_pc=int(b), chord_type=str(c))
                                          for t, r, b, c in conn.execute(
            "select at_tick, root_pc, bass_pc, chord_type from tScoreChord where movement = ? order by at_tick, seq",
            (movement,)))
        common: dict = {"labels": labels, "bar_length": Fraction(num, den), "grid": grid, "shortest": shortest,
                        "span": ruled_hand_span()}
        out[(num, den)].append((staff_grips(onsets=upper, upper=True, safe=_sounding(lower), **common),
                                staff_grips(onsets=lower, upper=False, safe=lambda _tick: True, **common)))
    return out


def _write(path: Path, header: str, table: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(header + yaml.safe_dump(table, sort_keys=False, default_flow_style=None, width=118),
                    encoding="utf-8", newline="\n")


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
    parser.add_argument("--out", default=str(_MINED / "figure_plan.yaml"))
    parser.add_argument("--grips-out", default=str(_MINED / "grip_plan.yaml"))
    parser.add_argument("--contrast", action="store_true")
    parser.add_argument("--bach", default=str(_REPO / "corpus" / "canonical.db"))
    args = parser.parse_args()
    if args.contrast:
        _contrast(args.bach)
        return
    conn = sqlite3.connect(f"file:{args.db}?mode=ro", uri=True)
    stamp: dict = to_json(stamp_of(conn, args.db))
    table: dict[str, object] = {
        "corpus_stamp": stamp,
        "metres": {f"{num}/{den}": {**figure_table([m for m, _lh in ms]),
                                     "lower_part": lower_part_table([lh for _m, lh in ms])}
                   for (num, den), ms in sorted(_movements(conn, "1 = 1").items())},
    }
    grips: dict[str, object] = {
        "corpus_stamp": stamp,
        "metres": {f"{num}/{den}": grip_table(ms, grid=_GRIP_METRES[(num, den)][0],
                                              shortest=_GRIP_METRES[(num, den)][1])
                   for (num, den), ms in sorted(_grip_movements(conn).items())},
    }
    for metre, metre_grips in grips["metres"].items():
        assert_covers(metre_grips, table["metres"][metre], metre=metre)
    _write(Path(args.out), _HEADER, table)
    _write(Path(args.grips_out), _GRIPS_HEADER, grips)
    print(f"wrote {args.out}: " + ", ".join(f"{k} {v['movements']}" for k, v in table["metres"].items())
          + f"; {args.grips_out}: " + ", ".join(f"{k} {v['movements']}" for k, v in grips["metres"].items()))


if __name__ == "__main__":
    main()
