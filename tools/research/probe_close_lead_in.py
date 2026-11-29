# lawcheck: M008 analysis tool
"""probe_close_lead_in -- how much AT-HOME room precedes the close's departure? (#0386)

    .venv\\Scripts\\python.exe tools\\research\\probe_close_lead_in.py --db corpus\\canonical.db [--slice invention]

`CLOSE_LEAD_IN_BARS = 3` is D018's own named debt (#0386): the lead-in is defined by
`planner_authority_specs.md` as "the bars immediately preceding the departure, still harmonically
at home, where the texture gathers", and its WIDTH is read off a pooled band -- the measured
"2-4 bars from the close" of `planner_authority_measurements.md` S3, whose next bucket out (5-8)
is non-significant in all three classes. D018 draws a piece's own value from a per-movement spread
**where the corpus gives one**, and S3's own caveat says the per-movement variation of its
multipliers is unmeasured.

This probe measures the one per-movement quantity the definition makes available without inventing
a second one: the **at-home room**, the run of consecutive TONIC-prevailing bars immediately before
the close's departure. It is the harmonic extent inside which a lead-in of any width must fit, and
it is a FEASIBILITY reading, not a proposal to draw the lead-in from it -- the lead-in is a TEXTURE
band (S3 measures busy-voice rates, not harmony), and measuring one and reporting the other is the
"headline from a partial view" habit `planner_authority_rejected.md` S7 exists to stop.

Bars are the corpus's own: prevailing-harmony tonic bars and the terminal non-tonic departure run
(`mine_register_harmony.tonic_bars` / `close_bars`), the same rule `mine_close_shape` uses. The two
populations are reported apart, because they are different musical situations:

  * **departing** -- the departure run is non-empty; the room is measured back from its first bar.
  * **never left** -- the bar before the final cadence is already tonic (`mine_close_shape` rule 3
    drops these from the close-length population); the room is measured back from the final bar.

Reports only; writes no artefact. A005: deterministic, no RNG. A010: argv parsed here, outside
`src/`, and it throws rather than degrading (L021).
"""
from __future__ import annotations

import sys
from pathlib import Path
from statistics import median

from analysis.io.barring import partition_barrable

from mine_register_common import MovementRef, open_ro, quantiles, strict_two_voice
from mine_register_harmony import close_bars, final_cadence, grid_of, tonic_bars

_DEFAULT_DB: str = "corpus/canonical.db"


def _room(conn, movement_id: int) -> tuple[str, int] | None:
    """(population, at-home bars immediately before the close), or None with no known final."""
    fc = final_cadence(conn, movement_id)
    if fc is None:
        return None
    grid = grid_of(conn, movement_id)
    departure: set[int] = close_bars(conn, movement_id, grid)
    first: int = min(departure) if departure else fc[0]
    at_home = tonic_bars(conn, movement_id, grid)
    bar: int = first - 1
    run: int = 0
    while bar >= 1 and at_home.get(bar) is True:
        run += 1
        bar -= 1
    return ("departing" if departure else "never left", run)


def _report(runs: list[int], *, label: str) -> None:
    """The distribution, and how much of it a 3-bar lead-in would overrun."""
    assert runs, f"{label}: no movement measured"
    xs: list[int] = sorted(runs)
    sys.stdout.write(
        f"  {label:11s} n {len(xs):4d}"
        f"  p10 {quantiles(xs, [0.10])[0]:.1f}"
        f"  median {median(xs):.1f}"
        f"  p90 {quantiles(xs, [0.90])[0]:.1f}"
        f"  max {xs[-1]:3d}"
        f"   room for 3 bars in {sum(1 for x in xs if x >= 3)}/{len(xs)}"
        f"   room for 0 in {sum(1 for x in xs if x == 0)}\n")


def main(argv: list[str]) -> int:
    """Measure and report; 0 always (a refusal throws, L021)."""
    db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
    name: str = argv[argv.index("--slice") + 1] if "--slice" in argv else ""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = open_ro(db)
    refs: list[MovementRef] = strict_two_voice(conn)
    if name:
        refs = [r for r in refs if r.effective_genre == name]
        assert refs, f"no strict-2-voice movement carries genre {name!r}"
    barrable = set(partition_barrable(conn, tuple(r.movement_id for r in refs)).barrable)
    by_population: dict[str, list[int]] = {"departing": [], "never left": []}
    no_final: int = 0
    for ref in [r for r in refs if r.movement_id in barrable]:
        row = _room(conn, ref.movement_id)
        if row is None:
            no_final += 1
            continue
        by_population[row[0]].append(row[1])
    sys.stdout.write(
        f"\n{name or 'strict-2-voice corpus'}: at-home bars immediately before the close "
        f"({no_final} movements state no final cadence)\n")
    for population, runs in by_population.items():
        _report(runs, label=population)
    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
