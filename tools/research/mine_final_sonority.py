"""Mine Bach's FINAL SONORITIES, unbiased by the double-stop refusal (#0399).

    python tools/research/mine_final_sonority.py --db <canonical.db> --max-actuators 2

Writes `data/mined/_corpus/final_sonority.yaml`: how often #0399's proposed `final_sonority`
rule -- every upper pitch a unison/octave, third or fifth above the bass -- would refuse a real
Bach ending.

WHY IT IS MEASURED AGAIN. #0399's 2026-09-16 calibration put the refusal rate at 7.3%, and said
in the same breath why that number cannot be trusted: it read the ending through the engine's
note domain, which refuses a DOUBLE-STOPPED movement whole -- 159 of 285 barrable movements. A
final chord is exactly where a keyboard hand plays two notes at once, so the exclusion is
correlated with the thing being measured, and what survived was the thin-textured tail. This
run takes the finding's own first honest option: the sonority is read from ALL sounding pitches
rather than per-voice lines, so a double stop is two chord members and not a refusal, and no
voice model is needed at all. Census: `analysis.harmony.final_sonority`.

Population: every canonical movement the slice admits, BARRABLE (`analysis.io.barring`) and
single-metre. Both exclusions are counted and named in the artefact, never quietly dropped.
Notes arrive ornament-COLLAPSED, so a movement ending in a trill reads as the note it ends on
rather than as the trill's last auxiliary; a run the pass declines to name is counted too.

Only the INTERVAL clause is measurable. The rule's other clause -- the bass on the final slot's
root -- reads a planned harmonic grid, and Bach's did not survive him.

A010: argv is read out here. The out path is DERIVED from `analysis.io.paths`, never argv.
"""
import os
import sqlite3
import sys
from pathlib import Path

from analysis.harmony.final_sonority import (
    ADMITTED_CLASSES, FinalSonority, class_tally, final_sonority, shares)
from analysis.io.barring import partition_barrable
from analysis.io.canonical_grid import movement_grid
from analysis.io.canonical_stream import signed_streams
from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from analysis.io.mined_report import render_flow, render_head, render_mapping
from analysis.io.paths import mined_dir
from analysis.io.selection import Slice, select_movements
from analysis.io.tool_args import required_flag

_OUT_NAME: str = "final_sonority.yaml"
_CORPUS_DIR: str = "_corpus"
_USAGE: str = "python tools/research/mine_final_sonority.py --db <canonical.db> --max-actuators <n>"
_SLICE_NAME: str = "final_sonority"
_INTERVAL_NAMES: tuple[str, ...] = (
    "unison_octave", "minor_second", "major_second", "minor_third", "major_third",
    "fourth", "tritone", "fifth", "minor_sixth", "major_sixth", "minor_seventh",
    "major_seventh")


def _sonority(conn: sqlite3.Connection, *, movement: int) -> "tuple[FinalSonority, int] | str":
    """One movement's final sonority and its uncollapsed-ornament count, or why it is skipped."""
    grid = movement_grid(conn, movement)
    if len(grid.metre.segments) != 1:
        return f"multi_metre:{len(grid.metre.segments)}"
    segment = grid.metre.segments[0]
    streams, refusals = signed_streams(
        conn, movement, grid=grid, metre=(segment.num, segment.den))
    notes = [(n.onset, n.duration, n.pitch) for stream in streams.values() for n in stream]
    if not notes:
        return "no_notes"
    return final_sonority(notes=notes), len(refusals)


def mine(*, db: Path, max_actuators: int) -> dict:
    """Read every barrable, single-metre movement of the slice and take its last chord."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    # The census reads PITCHES at the last onset, never a treble/bass split, so the
    # solo-string exclusion `selection` now defaults to (#0523) does not apply: a solo
    # cello suite's close is a real Bach ending, which is the whole question #0399 asks.
    ids = tuple(select_movements(conn, Slice(name=_SLICE_NAME, max_actuators=max_actuators,
                                             admit_solo_string=True)))
    barring = partition_barrable(conn, ids)
    stamp = stamp_of(conn, str(db))
    rows: list[FinalSonority] = []
    clean: list[FinalSonority] = []
    skipped: dict[str, int] = {"unbarred": len(barring.unbarred)}
    for movement in barring.barrable:
        got = _sonority(conn, movement=movement)
        if isinstance(got, str):
            skipped[got.split(":")[0]] = skipped.get(got.split(":")[0], 0) + 1
            continue
        sonority, refusals = got
        rows.append(sonority)
        if not refusals:
            clean.append(sonority)
    conn.close()
    return {"stamp": stamp, "sonorities": rows, "clean": clean, "skipped": skipped,
            "in_slice": len(ids), "max_actuators": max_actuators}


def _refused_examples(sonorities: list[FinalSonority]) -> list[list[object]]:
    """Every refused ending, by the interval class that refused it -- the finding's own
    'characterise WHICH endings it refuses' step, so a reader sees the shape not just the rate."""
    out: dict[int, int] = {}
    for sonority in sonorities:
        for cls in sonority.upper_classes:
            if cls not in ADMITTED_CLASSES:
                out[cls] = out.get(cls, 0) + 1
    return [[_INTERVAL_NAMES[cls], count] for cls, count in sorted(out.items())]


def render(*, result: dict) -> str:
    """The whole YAML document (hand-rolled; never yaml.dump)."""
    rows: list[FinalSonority] = result["sonorities"]
    judged = [s for s in rows if not s.single_pitch]
    tally = class_tally(rows)
    measured_shares = shares(rows)
    lines = render_head(
        rel_path=f"data/mined/{_CORPUS_DIR}/{_OUT_NAME}",
        purpose=[
            "How often #0399's proposed `final_sonority` rule -- every upper pitch a",
            "unison/octave, third or fifth above the bass, compounds included -- would",
            "refuse a real Bach ending.",
            "The sonority is EVERY pitch sounding across the movement's latest onset, held",
            "notes included, deduplicated, lowest taken as the bass. Read from the pitches",
            "and NOT from per-voice lines, which is the whole point: the 2026-09-16",
            "calibration refused 159 of 285 barrable movements as double-stopped, and a",
            "final chord is exactly where a hand plays two notes at once.",
            "Census: src/analysis/harmony/final_sonority.py. For #0399.",
        ],
        regenerate=_USAGE.replace("<n>", str(result["max_actuators"])),
        stamp=result["stamp"],
        population={"slice": f"max_actuators={result['max_actuators']}",
                    "movements_in_slice": result["in_slice"],
                    "measured": len(rows), "skipped": sum(result["skipped"].values())},
        caveats=[
            "Only the INTERVAL clause is measured. The rule's other clause -- the bass on "
            "the final slot's root -- reads a planned harmonic grid, and Bach's did not "
            "survive him, so a clean result here does not validate the whole rule.",
            "A movement ending on ONE pitch has no interval to judge. It is ADMITTED and "
            "counted apart: #0399's P3 measured this at 22.6%, so a rule demanding an "
            "interval would refuse a fifth of the corpus outright.",
            "A unison doubled between two actuators is ONE chord member. Counting it twice "
            "would inflate the unison/octave share this census exists to stop over-reading.",
            "`ornamented` counts movements carrying a run the collapse pass DECLINED to "
            "name. Whether such a run sits at the final onset is not measured, so those "
            "movements may still read a raw ornament note as the ending.",
            "A share whose denominator is zero is written null. Nothing is divided by zero.",
        ])
    lines += ["skipped:"]
    lines += render_mapping(result["skipped"], indent=2)
    lines += ["totals:"]
    lines += render_mapping(
        {"measured": len(rows), "judged": len(judged),
         "single_pitch": len(rows) - len(judged),
         "refused": sum(1 for s in judged if s.refused),
         "upper_pitches": sum(len(s.upper_classes) for s in rows),
         "ornament_runs_unnamed": len(rows) - len(result["clean"])}, indent=2)
    lines += ["# The ornament caveat's own control: the same shares over ONLY the movements",
              "# whose every run the collapse pass could name. If they track the headline,",
              "# an unnamed run is not what is deciding the refusal rate."]
    lines += ["ornament_clean_subset:"]
    lines += render_mapping(
        {"measured": len(result["clean"]),
         **{name: (None if value is None else round(value, 4))
            for name, value in shares(result["clean"]).items()}}, indent=2)
    lines += ["shares:"]
    lines += render_mapping(
        {name: (None if value is None else round(value, 4))
         for name, value in measured_shares.items()}, indent=2)
    lines += ["refused_by_interval:" + (" []" if not judged else "")]
    lines += [f"  - {render_flow(row)}" for row in _refused_examples(rows)]
    lines += ["interval_class_tally:"]
    lines += render_mapping({_INTERVAL_NAMES[cls]: tally[cls] for cls in sorted(tally)},
                            indent=2)
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(required_flag(argv, "--db", usage=_USAGE))
    max_actuators = int(required_flag(argv, "--max-actuators", usage=_USAGE))
    result = mine(db=db, max_actuators=max_actuators)
    out = os.path.join(mined_dir(_CORPUS_DIR), _OUT_NAME)
    with open(out, "w", encoding="ascii", newline="\n") as handle:
        handle.write(render(result=result))
    print(f"{out}: {len(result['sonorities'])} measured, "
          f"{sum(result['skipped'].values())} skipped")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
