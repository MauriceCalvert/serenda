"""Mine how a SEVENTH is realised in the corpus -- finding #0291, question 3.

    python tools/mine_seventh_realisation.py [--slice preludes] [--db corpus/canonical.db]

#0291 question 3 asks whether the broken-chord renderer should voice a planned seventh
literally. It is a measurement wearing a design question's clothes, and it is measured
FIRST, before questions 1 and 2 are answered at all (ruled 2026-08-07). This is that
measurement.

THE AUTHORED RULES, fixed before the mine ran (the #0283 lesson -- a number nobody can
reproduce is not a measurement):

  1 POPULATION. The staged `preludes` slice, corpus-stamp-checked -- the SAME 96 movements
    `mine_chord_quality.py` built S18's draw table from. The question is about that table's
    sevenths, so it must be that table's population, not a wider one that would answer
    about different music. The 2-ACTUATOR subset is reported beside it, because the
    generator's texture is two voices and a four-actuator movement can state a seventh
    vertically in a way the generator cannot.

  2 A SEVENTH SPAN is one whose chord has a `seventh` rung -- read from
    `interpret_chords.inversion`, never from a quality name list here. A second spelling of
    "which qualities have a seventh" is a vocabulary that goes stale the day a template is
    added; the template table already knows.

  3 THE CONTROL IS THE ROOT, THIRD AND FIFTH OF THE SAME SPANS, plus the triad spans. A
    bare rate for the seventh decides nothing: "the seventh is stated at the onset 34% of
    the time" is a verdict only against what a chord tone beyond question scores on the
    same instrument in the same music.

  4 NOTHING IS READ OFF A LABEL. See `analysis/harmony/harmony_rungs.py`: the role layer
    calls the seventh a chord tone by construction, so every fact here comes from the notes.

  5 NO ARTEFACT IS WRITTEN. The product is a ruling in `planner_authority_measurements.md`
    S8.10 and #0291, not a table the engine reads; a staged YAML nothing consumes is
    clutter that later reads as a promoted grammar.

A010: the argv parsing lives here, outside `src/`, and throws rather than degrading (L021).
"""
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis.harmony.harmony_rung_report import RungRow, render          # noqa: E402
from analysis.harmony.harmony_rungs import predecessors, read_rungs       # noqa: E402
from analysis.io.corpus_provenance import (                               # noqa: E402
    require_current_interpret, stamp_of,
)
from analysis.io.mined_slice import slice_movements                       # noqa: E402
from corpus.tools.canonical.decorate_read import read_movement            # noqa: E402

_DEFAULT_DB: str = "corpus/canonical.db"
_DEFAULT_SLICE: str = "preludes"
_TRIAD_RUNGS: tuple[str, ...] = ("root", "third", "fifth")
_SEVENTH_RUNGS: tuple[str, ...] = _TRIAD_RUNGS + ("seventh",)
# A movement needs this many seventh spans before its own rate is a habit rather than noise;
# the same floor `mine_chord_quality` puts under a per-movement quality profile.
_MOVEMENT_FLOOR: int = 20
_SPAN_QUERY: str = """
    SELECT onset, span, root_pc, quality, inversion
    FROM tHarmony WHERE movement = ? ORDER BY onset
"""
_ACTUATOR_QUERY: str = "SELECT ID, actuators FROM vMovement WHERE ID IN ({places})"


def movement_rows(*, conn: sqlite3.Connection, movement: int,
                  actuators: int) -> list[RungRow]:
    """Every chord tone of every span of one movement."""
    notes = read_movement(conn, movement, policy="flagged")
    before = predecessors(notes)
    out: list[RungRow] = []
    for onset, span, root_pc, quality, inversion in conn.execute(_SPAN_QUERY, (movement,)):
        rungs = read_rungs(notes=notes, before=before, lo=float(onset),
                           hi=float(onset) + float(span), root_pc=int(root_pc),
                           quality=str(quality))
        seventh = any(reading.rung == "seventh" for reading in rungs)
        out.extend(RungRow(movement=movement, actuators=actuators, seventh_chord=seventh,
                           inversion=int(inversion), reading=reading) for reading in rungs)
    return out


def collect(*, db: Path, slice_name: str) -> list[RungRow]:
    """Read the whole population. The interpret stamp is checked FIRST: a Tier-2 layer the
    code has moved past would answer about labels no current code stands behind."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    works = slice_movements(conn=conn, db=str(db), slice_name=slice_name)
    query = _ACTUATOR_QUERY.format(places=",".join("?" * len(works)))
    counts = {int(mid): int(n) for mid, n in conn.execute(query, list(works))}
    rows: list[RungRow] = []
    for movement in sorted(works):
        rows.extend(movement_rows(conn=conn, movement=movement,
                                  actuators=counts[movement]))
    conn.close()
    assert rows, f"{db}: slice {slice_name!r} has movements but no tHarmony span"
    return rows


def report(*, rows: list[RungRow], stamp: tuple[str, ...]) -> list[str]:
    """The whole report: both populations, sevenths then the triad control."""
    out: list[str] = [f"corpus: {', '.join(stamp)}"]
    for label, cut in (("SLICE (<= 4 actuators)", rows),
                       ("TWO-ACTUATOR SUBSET", [r for r in rows if r.actuators == 2])):
        for kind, rungs in (("seventh spans", _SEVENTH_RUNGS),
                            ("triad spans (control)", _TRIAD_RUNGS)):
            want = len(rungs) == len(_SEVENTH_RUNGS)
            out.append("")
            out.extend(render(rows=[r for r in cut if r.seventh_chord == want],
                              label=f"{label} -- {kind}", rungs=rungs,
                              floor=_MOVEMENT_FLOOR))
    return out


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
    slice_name = argv[argv.index("--slice") + 1] if "--slice" in argv else _DEFAULT_SLICE
    rows = collect(db=db, slice_name=slice_name)
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    stamp = stamp_of(conn, str(db)).derivations
    conn.close()
    for line in report(rows=rows, stamp=stamp):
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
