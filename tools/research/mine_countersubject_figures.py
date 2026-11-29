"""Mine Bach's COUNTERSUBJECT FIGURES from the canonical corpus (sg_engaging_subjects_solution.md 4.7).

    python tools/research/mine_countersubject_figures.py [--db corpus/canonical.db] [--out <path>]

The line countersubject is CONSTRUCTED against a frozen subject from Bach's own countersubject
figures, drawn from mined distributions only (the operator's gesture method). This is that
measurement, committed as data: the per-beat rhythmic conversation with the answer, the beat
figures, the beat skeleton, the note motion, the leap sizes and the strong-beat verticals of the
line the first voice plays against the first answer, over the preferred inventions, sinfonias and
WTC fugues. The pure mine lives in `analysis.device.extract_countersubject` and its siblings; this
is the thin argv-and-IO shell (A010). It writes `data/mined/_corpus/`, read live from there by
`counterpoint.cs_build_table`.

The run prints the shares the design's measurement states, so reproducing it is checked by reading
the run.
"""
import json
import sqlite3
import sys
from pathlib import Path

from analysis.device.countersubject_types import CsCensus, CsTables
from analysis.device.extract_countersubject import extract_windows
from analysis.device.extract_countersubject_io import emit, read_movements
from analysis.device.extract_countersubject_tables import tabulate
from analysis.io.corpus_provenance import stamp_of, to_json

_DEFAULT_DB: str = "corpus/canonical.db"
_DEFAULT_OUT: str = "data/mined/_corpus/countersubject_figures.yaml"


def _shares(counts: dict, keys: tuple) -> str:
    """Each named key's share of the table's total, in percent."""
    total: int = sum(counts.values())
    return " / ".join(f"{k} {100 * counts[k] / total:.1f}" for k in keys)


def _report(census: CsCensus, tables: CsTables) -> None:
    """The shares the design's measurement states (P1 all), for reading against it."""
    figures: dict[str, int] = {}
    for per_bucket in tables.figures_by_attacks.values():
        for name, n in per_bucket.items():
            figures[name] = figures.get(name, 0) + n
    print(f"  used {len(census.windows)} of {census.movements}; skipped {census.skipped}")
    print(f"  figures % of {tables.beats_crotchet} crotchet beats: "
          f"{_shares(figures, ('single', 'two-step', 'turn'))}")
    print(f"  skeleton moves %: {_shares(tables.skeleton_moves, tuple(tables.skeleton_moves))}; "
          f"{_shares(tables.skeleton_turns, ('continue',))}")
    print(f"  note moves %: {_shares(tables.note_moves, tuple(tables.note_moves))}; "
          f"{_shares(tables.note_turns, ('continue',))}")
    print(f"  beat_attacks, answer 1, %: {_shares(dict(enumerate(tables.beat_attacks[1])), (0, 1, 2, 3, 4))}")
    verticals = tables.strong_attack_verticals
    print(f"  strong-attack verticals %: {_shares(verticals, tuple(verticals))}")
    print(f"  crotchet beats {tables.beats_crotchet} of {tables.beats} (the three per-beat tables); "
          f"by beat width in 16ths {tables.beats_by_beat_width}; excluded {tables.excluded}")


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(argv[argv.index("--db") + 1] if "--db" in argv else _DEFAULT_DB)
    out = Path(argv[argv.index("--out") + 1] if "--out" in argv else _DEFAULT_OUT)
    assert db.is_file(), (
        f"corpus DB not found: {db}. The canonical corpus is gitignored and lives in the main "
        f"checkout only (CLAUDE.md); run this mine with --db pointing at it.")
    conn = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    census = extract_windows(read_movements(conn))
    tables = tabulate(census.windows)
    stamp_json = json.dumps(to_json(stamp_of(conn, db.name)))
    conn.close()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(emit(census=census, tables=tables, stamp_json=stamp_json), encoding="utf-8")
    print(f"{out}: {len(census.windows)} windows, {tables.beats} whole beats")
    _report(census, tables)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
