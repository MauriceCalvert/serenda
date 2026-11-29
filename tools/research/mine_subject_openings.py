"""Mine J.S. Bach's opening HEADS voice-faithfully from the canonical corpus, and the SPIN his subjects make after
them (subject_quality_first.md P2 and P4).

    .venv/Scripts/python.exe tools/research/mine_subject_openings.py --db <main checkout>/corpus/canonical.db
        [--out-dir data/mined/_corpus]

Each preferred BWV movement's opening is read one PART at a time: the subject part is chosen by imitation,
and its head is that part's own single line, so no note leaks in from another part (operator rulings R2 and
Q1, 2026-09-29). The pure mine lives in `analysis.device.extract_subject_openings` and its siblings; this is
the thin argv-and-IO shell (A010). It writes `subject_heads.yaml`, read live by
`counterpoint.subject_heads_library` (the library's head source; the canons keep subject_geometry.yaml), and
`subject_spin.yaml` -- the spin census of the imitated openings, each subject to its answer
(`analysis.device.spin_census`), read live by `counterpoint.spin_table`, and beside it the `endings` section:
the degree each of those subjects ends on, by the degree it opened on (`analysis.device.subject_endings_census`),
and the `close` section: the interval into that last note and the last two note values
(`analysis.device.subject_close_census`), both read live by `counterpoint.subject_endings` (operator ruling
2026-09-29; subject_quality_first.md addendum A5).

The corpus is gitignored and lives in the main checkout only, so a worktree passes --db pointing there; the
DB is opened read-only. The run reads its own table back through the library's loader (so a table the
library would refuse fails here) and prints the numbers the design predicts, so reproducing it is checked by
reading the run; the spin table is read back through its loader the same way, and its headline numbers and
the parse's diagnostics are printed per head length; the endings are read back through theirs, and Bach's
ending shares, pooled and per opening degree, and the library's weights over all seven degrees (ruling E1)
are printed; the close is
read back through its loader, and how Bach reaches his last note and his (lead, final) values are printed.
"""
import json
import sqlite3
import sys
from collections import Counter
from collections.abc import Callable
from pathlib import Path

from analysis.device.extract_countersubject_io import _flow, _quoted
from analysis.device.extract_subject_openings import SubjectOpening
from analysis.device.extract_subject_openings_io import POPULATION, read_openings
from analysis.device.spin_census import (
    SPIN_HEADER, SPIN_PARSER, SPIN_POPULATION, census_of, emit_spin, spin_subjects)
from analysis.device.spin_census_report import diagnostics, headlines
from analysis.device.subject_close_census import close_census, close_population_line, close_report, emit_close
from analysis.device.subject_endings_census import emit_endings, endings_census, population_line
from analysis.device.subject_heads_table import emit, heads_table
from analysis.io.corpus_provenance import stamp_of, to_json
from counterpoint.gesture_class import class_weights_over, prior_of, schedule_over
from counterpoint.spin_table import read_spin
from counterpoint.subject_endings import read_endings, weights_over
from counterpoint.subject_heads_library import (
    HEAD_LENGTHS, HeadRow, drawable, in_population, lends_rhythm, read_table, shapes_over)

_DEFAULT_OUT_DIR: str = "data/mined/_corpus"
_TABLE_NAME: str = "subject_heads.yaml"
_SPIN_NAME: str = "subject_spin.yaml"
# The design's spot rows (P2 prediction): four openings whose old top-line read leaked or misread.
_SPOT_BWV: tuple[str, ...] = ("776", "872", "784", "827")
# The design's worked schedule: 12 slots under the unbiased archetype (P3 prediction).
_SCHEDULE_SLOTS: int = 12
_SCHEDULE_ARCHETYPE: str = "mixed"
# The library's opening degrees (subject_dcp_brief: the tonic or the dominant): its weights printed per opening.
_OPENINGS: tuple[int, ...] = (1, 5)


def _any_row(row: HeadRow) -> bool:
    """Every row: the unfiltered table, reported beside the population and drawable filters."""
    return True


def _distinct(table: dict[int, tuple[HeadRow, ...]], keep: Callable[[HeadRow], bool],
              field: str) -> dict[int, int]:
    """Per n, the distinct values of one row field over the rows *keep* admits."""
    return {n: len({getattr(row, field) for row in rows if keep(row)}) for n, rows in table.items()}


def _starts(table: dict[int, tuple[HeadRow, ...]], keep: Callable[[HeadRow], bool]) -> dict[int, dict[str, int]]:
    """Per n, the count mass of the rows *keep* admits by where Bach started the head."""
    mass: dict[int, Counter[str]] = {n: Counter() for n in table}
    for n, rows in table.items():
        for row in (r for r in rows if keep(r)):
            mass[n][row.start] += row.count
    return {n: dict(sorted(counts.items())) for n, counts in mass.items()}


def _report(out: Path, table: dict) -> None:
    """The numbers the design states (P2, P3), for reading against it."""
    read = read_table(out)
    print(f"  distinct shapes per n: all {_distinct(read, _any_row, 'shape')}; population "
          f"{_distinct(read, in_population, 'shape')}; drawable {_distinct(read, drawable, 'shape')}")
    print(f"  distinct rhythms per n: all {_distinct(read, _any_row, 'rhythm')}; drawable "
          f"{_distinct(read, drawable, 'rhythm')}; lending (drawable, started on a beat) "
          f"{_distinct(read, lends_rhythm, 'rhythm')}")
    print(f"  head starts per n (count mass): population {_starts(read, in_population)}; drawable "
          f"{_starts(read, drawable)}")
    mass = {n: (sum(r.count for r in rows if drawable(r)), sum(r.count for r in rows if in_population(r)),
                sum(r.count for r in rows if in_population(r) and r.chromatic_unison)) for n, rows in read.items()}
    print(f"  population count mass per n (drawable / population / chromatic): {mass}")
    prior = prior_of(shapes_over(read, admitted=False))
    print(f"  library prior: {', '.join(f'{c} {p:.4f}' for c, p in prior.items())}")
    print(f"  library schedule({_SCHEDULE_SLOTS}, {_SCHEDULE_ARCHETYPE!r}): "
          f"{schedule_over(_SCHEDULE_SLOTS, class_weights_over(prior, _SCHEDULE_ARCHETYPE))}")
    for row in table["movements"]:
        if row["bwv"] in _SPOT_BWV:
            print(f"  spot BWV {row['bwv']} {row['title']!r}: {row['selection']}, part {row['part_ordinal']} "
                  f"of {row['parts']}, shape {row['shape']}, rhythm {row['rhythm']}, answer {row['answer_onset']}, "
                  f"start {row['start']} at {row['start_offset']} of {row['start_metre']}")


def _spin(out: Path, openings: list[SubjectOpening], stamp_json: str) -> None:
    """Write the spin census, read it back through the library's loader and print what the design states."""
    subjects = spin_subjects(openings)
    census = {h: census_of(subjects, h) for h in HEAD_LENGTHS}
    meta = [f"  corpus: {stamp_json}", f"  population: {_quoted(SPIN_POPULATION)}",
            f"  parser: {_quoted(SPIN_PARSER)}", f"  subjects_by_h: {_flow({h: census[h]['subjects'] for h in census})}",
            population_line(), close_population_line()]
    endings = endings_census(openings)
    sections = [*emit_endings(endings), *emit_close(close_census(openings))]
    out.write_text(emit_spin(census=census, header=SPIN_HEADER, meta=meta) + "\n".join(sections) + "\n",
                   encoding="utf-8")
    tables = read_spin(out)
    print(f"{out}: {len(subjects)} imitated subjects; per h {', '.join(f'{h}: {t.subjects}' for h, t in tables.items())}")
    for h, table in tables.items():
        print(f"  h={h} headlines {headlines(table)}")
        print(f"  h={h} diagnostics {diagnostics(subjects, h)}")
    _endings(out, endings["skipped"])
    print("\n".join(close_report(out, openings)))


def _endings(out: Path, skipped: dict[str, int]) -> None:
    """Bach's subject endings, read back through the library's loader: pooled, per opening degree, and the
    library's weights per opening over all seven degrees (ruling E1)."""
    grid = read_endings(out)
    pooled = {d: sum(row[d] for row in grid.values()) for d in grid}
    print(f"  endings: {sum(pooled.values())} subjects, skipped {skipped}; last degree pooled {pooled}")
    for d0 in _OPENINGS:
        print(f"  endings opening on {d0} (n={sum(grid[d0].values())}): {grid[d0]}")
        weights = weights_over(grid, frozenset(grid[d0]), d0)
        print(f"    the library's weights, all seven degrees: "
              f"{', '.join(f'{d} {float(w):.4f}' for d, w in weights.items())}")


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(argv[argv.index("--db") + 1]) if "--db" in argv else None
    assert db is not None and db.is_file(), (
        f"corpus DB not found: {db}. The canonical corpus is gitignored and lives in the main checkout only "
        f"(CLAUDE.md): pass --db D:/projects/serenda/corpus/canonical.db, the main checkout's DB, opened read-only.")
    out_dir = Path(argv[argv.index("--out-dir") + 1] if "--out-dir" in argv else _DEFAULT_OUT_DIR)
    out = out_dir / _TABLE_NAME
    conn = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    openings, skipped = read_openings(conn)
    stamp_json = json.dumps(to_json(stamp_of(conn, db.name)))
    conn.close()
    table = heads_table(openings)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(emit(table=table, population=POPULATION, skipped=dict(skipped), stamp_json=stamp_json),
                   encoding="utf-8")
    print(f"{out}: {len(openings)} heads of {len(openings) + sum(skipped.values())} movements read; "
          f"by selection {table['by_selection']}")
    print(f"  skipped {dict(sorted(skipped.items()))}")
    _report(out, table)
    _spin(out_dir / _SPIN_NAME, openings, stamp_json)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
