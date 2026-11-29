# lawcheck: M008 a measurement tool -- one function per block of the artefact; cut at a statement count it would scatter the measurements away from the report they build
"""Mine a slice's PANEL LAYOUT facts: how long Bach's development devices run, and where his
sequences sit against his held key areas.

    python tools/research/mine_panel_layout.py --db <canonical.db> --slice <name>

Writes `data/mined/<slice>/panel_layout.yaml`, the corpus half of fingerprints W1's layout
settle (`docs/Tier3_Design/algorithmic_fingerprints.md` section 4 W1, LS1 facts 1-4):

  * `span_runs` -- per episode device, the run-length histogram whose `median_low` is the
    grammar's `span_bars` (`analysis.device.extract_span_bars.span_runs`), over the same
    discovery pieces (`detected_raw.json`) and members `extract_type_grammars.build_grammar`
    hands the span mine. The development draws a panel's span from it; the loader refuses a
    device whose median differs from the promoted grammar's, so the two stay one population.
  * `held_areas` -- sequences per INTERIOR held area (fact 2: `area_max`), and the classes of
    the runs that start in the opening home area (fact 3: `home_only`, and the per-work
    transition maximum that is `home_max`).
  * `spread` -- run starts by third of the development, and the first interior area's runs
    and bar share (fact 1: Bach's sequences fall where the bars are).
  * `per_work` -- each work's held areas, interior counts and opening classes, so every pooled
    number can be traced to the works that make it.

Core: `analysis.form.panel_layout` (held areas, the opening classes, the spread). The
sequences are `detect_seq_runs.sequence_runs` at the DETECT pass's floor over
`detect_devices.body_bars`; the exact entries are `analysis.form.entry_population`'s; the
subject lengths are `analysis.form.subject_length_read`'s.

A010: argv is read out here through `analysis.io.tool_args`; no `__main__` guard under
`src/` (check_a010). Both `--db` and `--slice` are REQUIRED (L021). The out path is DERIVED
from `analysis.io.paths.mined_dir`, never taken from argv.
"""
import os
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

from analysis.device.detect_devices import body_bars
from analysis.device.detect_modulate import MODULATE_MIN_BARS
from analysis.device.detect_seq import SEQ_MIN_BARS
from analysis.device.detect_seq_runs import flat_runs, sequence_runs
from analysis.device.discovery_io import load_decorated, read_discovery
from analysis.device.extract_span_bars import span_runs
from analysis.device.extract_type_grammars import slice_members
from analysis.form.entry_population import POPULATION_ROLES, entries_from_rows
from analysis.form.journey_stations import Area, areas_from_rows
from analysis.form.panel_layout import WorkLayout, classifiable, layout_of, pooled
from analysis.form.subject_length_read import subject_lengths
from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from analysis.io.membership import assert_pieces_present
from analysis.io.mined_report import render_flow, render_head, render_mapping
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.movement_voices import METRE_REFUSALS, metre_or_refusal
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag
from theory.metre import bar_length

_OUT_NAME: str = "panel_layout.yaml"
_DISCOVERY: str = "detected_raw.json"   # the slice's discovery: the span mine's own input
_USAGE: str = "python tools/research/mine_panel_layout.py --db <canonical.db> --slice <name>"
_THEME_SQL = ("SELECT off_lo, actuator, role, confidence FROM tTheme "
              "WHERE movement = ? ORDER BY off_lo")
_AREA_SQL = "SELECT bar_lo, bar_hi, key FROM tKeyArea WHERE movement = ? ORDER BY bar_lo, bar_hi"


def _spans(*, conn: sqlite3.Connection, db: Path, slice_name: str) -> dict[str, dict[int, int]]:
    """The episode run-length histograms over the discovery `build_grammar` mines from."""
    discovery = Path(mined_dir(slice_name)) / _DISCOVERY
    stamp, pieces = read_discovery(discovery)
    assert_pieces_present(conn, [int(p["piece_id"]) for p in pieces], db_label=db.name,
                          source=f"discovery {discovery.name}", artefact=stamp)
    return span_runs(pieces=pieces, members=slice_members(pieces=pieces, conn=conn))


def _areas(conn: sqlite3.Connection, movement: int) -> tuple[Area, ...]:
    return areas_from_rows(rows=conn.execute(_AREA_SQL, (movement,)).fetchall())


def _work(conn: sqlite3.Connection, *, movement: int, piece: object,
          metre: tuple[int, int], subject: "Fraction | None") -> WorkLayout | None:
    """One movement's layout: its floor-3 runs, its exact entries, its key areas -- None where its opening cannot be
    classed (`panel_layout.classifiable`: no subject length or exact entry under a non-transition opening run)."""
    bar: Fraction = bar_length(metre=metre)
    runs = flat_runs(sequence_runs(piece, body_bars(piece), min_bars=SEQ_MIN_BARS))
    rows = [row for row in conn.execute(_THEME_SQL, (movement,)).fetchall()
            if row[2] in POPULATION_ROLES]
    entries = entries_from_rows(rows=rows, runs=runs, bar_length=bar)
    exact = tuple(e for e in entries if e.exact)
    if not classifiable(areas=_areas(conn, movement), runs=runs, exact=exact, subject=subject):
        return None
    return layout_of(areas=_areas(conn, movement), runs=runs, exact=exact, subject=subject, bar_length=bar)


def mine(*, db: Path, slice_name: str) -> dict:
    """Read the staged slice and lay out every movement's held areas and sequence runs."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    by_work = works_to_movements(slice_movements(conn=conn, db=str(db), slice_name=slice_name))
    decorated = load_decorated(Path(mined_dir(slice_name)) / "decorated")
    subjects = subject_lengths(slice_name=slice_name)
    per_work: dict[str, WorkLayout] = {}
    refused: list[list[str]] = []
    raw: list[int] = []
    for work in sorted(by_work, key=work_sort_key):
        movement: int = by_work[work]
        metre = metre_or_refusal(conn, movement)
        if isinstance(metre, str):
            assert metre in METRE_REFUSALS, f"{work}: unknown metre refusal {metre!r}"
            refused.append([work, metre])
            continue
        subject = subjects[work][0] if work in subjects else None
        layout = _work(conn, movement=movement, piece=decorated[movement], metre=metre, subject=subject)
        if layout is None:
            refused.append([work, "no_subject_length"])
            continue
        per_work[work] = layout
        raw += [a.bar_hi - a.bar_lo + 1 for a in _areas(conn, movement)]
    result = {"stamp": stamp_of(conn, str(db)), "slice_name": slice_name,
              "n_works": len(by_work), "per_work": per_work, "refused": refused,
              "raw_areas": raw, "subjects": sum(1 for w in per_work if w in subjects),
              "span_runs": _spans(conn=conn, db=db, slice_name=slice_name)}
    conn.close()
    return result


def render(*, result: dict) -> str:
    """The whole YAML document (hand-rolled; never yaml.dump)."""
    per_work: dict[str, WorkLayout] = result["per_work"]
    raw: list[int] = result["raw_areas"]
    facts = pooled(list(per_work.values()))
    lines = render_head(
        rel_path=f"data/mined/{result['slice_name']}/{_OUT_NAME}",
        purpose=[
            "The imitative development's LAYOUT facts (fingerprints W1, the layout settle):",
            "how long each episode device runs (span_runs, the histogram the grammar's",
            "span_bars is the median_low of), how many sequences Bach puts in one interior",
            "held key area, what the opening home area holds after the exposition, and how",
            "his sequences spread over the development. Core: src/analysis/form/panel_layout.py.",
        ],
        regenerate=_USAGE.replace("<name>", result["slice_name"]),
        stamp=result["stamp"],
        population={"slice": result["slice_name"], "works_in_slice": result["n_works"],
                    "works_read": len(per_work), "refused": result["refused"],
                    "bars": sum(w.areas[-1][1] for w in per_work.values()),
                    "works_with_subject_length": result["subjects"],
                    "raw_key_areas": len(raw), "raw_one_bar_areas": raw.count(1),
                    "held_min_bars": MODULATE_MIN_BARS, "sequence_floor": SEQ_MIN_BARS},
        caveats=[
            f"Key areas are tKeyArea read HELD: an arrival is the onset of an area of "
            f"{MODULATE_MIN_BARS} or more bars in a key other than the previous held key. "
            f"The raw reading is stated beside it in population.",
            f"The reading is coarse: tKeyArea is read per bar at low confidence and "
            f"{raw.count(1)} of {len(raw)} raw areas are one bar long.",
            f"Every sequence count is a LOWER BOUND: the detector reads one root per bar, "
            f"needs a constant step and its floor is {SEQ_MIN_BARS} bars.",
        ])
    lines += ["span_runs:", *render_mapping(result["span_runs"], indent=2)]
    lines += ["held_areas:", *render_mapping({k: facts[k] for k in ("interior", "opening_home")},
                                             indent=2)]
    lines += ["spread:", *render_mapping(facts["spread"], indent=2)]
    lines += ["per_work:"]
    for work, layout in per_work.items():
        row = {"held_areas": [list(a) for a in layout.areas],
               "interior_runs": list(layout.interior_runs),
               "opening": [list(run) for run in layout.opening],
               "thirds": list(layout.thirds)}
        lines += [f"  {render_flow(work)}: {render_flow(row)}"]
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(required_flag(argv, "--db", usage=_USAGE))
    slice_name = required_flag(argv, "--slice", usage=_USAGE)
    result = mine(db=db, slice_name=slice_name)
    out = os.path.join(mined_dir(slice_name), _OUT_NAME)
    with open(out, "w", encoding="ascii", newline="\n") as handle:
        handle.write(render(result=result))
    print(f"{out}: {len(result['per_work'])} works, {len(result['refused'])} refused")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
