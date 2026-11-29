"""Mine a slice's INTERIOR CADENCES -- raw, cleaned, and by journey station.

    python tools/research/mine_interior_cadence.py --db <canonical.db> --slice <name>

Writes `data/mined/<slice>/interior_cadence.yaml`: what the corpus states
(`tCadence`, `is_final = 0`), then the same series after four counted hygiene passes
(`analysis.harmony.cadence_hygiene`), then where each surviving cadence sits on the
movement's key journey (`analysis.form.journey_stations`). W3 reads the cleaned series'
`by_station` block; the raw series stays beside it so no pass is invisible.

The slice is an ARGUMENT, never a genre this tool knows (M010): it mines preludes,
inventions, duetti and sinfonias through the same command.

A010: argv is read out here through `analysis.io.tool_args`; no `__main__` guard under
`src/` (check_a010). Both `--db` and `--slice` are REQUIRED (L021). The out path is DERIVED
from `analysis.io.paths.mined_dir`, never taken from argv. Movements with no `tKeyArea` row
(no home to be relative to) are COUNTED and skipped, never silently dropped; a movement with
a home but no interior cadence is KEPT (an empty list is the real datum).
"""
import os
import sqlite3
import sys
from collections import Counter
from pathlib import Path

from analysis.device.detect_devices import body_bars
from analysis.device.detect_seq import SEQ_MIN_BARS
from analysis.device.detect_seq_runs import flat_runs, sequence_runs
from analysis.device.discovery_io import load_decorated
from analysis.form.entry_population import POPULATION_ROLES, bar_of, entries_from_rows
from analysis.form.journey_stations import areas_from_rows, station_at
from analysis.harmony.cadence_hygiene import clean
from analysis.harmony.cadence_mine import aggregate, movement_cadences
from analysis.harmony.cadence_mine_report import out_name, render
from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.movement_voices import METRE_REFUSALS, metre_or_refusal
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag
from common.constants import JOURNEY_STATIONS
from theory.metre import bar_length

_USAGE: str = "python tools/research/mine_interior_cadence.py --db <canonical.db> --slice <name>"
# The confidence floor on a stated cadence. The staged interior cadences run 0.55-0.90, so
# 0.5 keeps them all and still rejects an un-scored arrival; a floor, not a tuned knob.
_CONFIDENCE_FLOOR: float = 0.5
_HOME = "SELECT bar_lo, bar_hi, key FROM tKeyArea WHERE movement = ? ORDER BY bar_lo, bar_hi"
_CADENCES = ("SELECT bar, type, strength, key, confidence FROM tCadence "
             "WHERE movement = ? AND is_final = 0 AND confidence >= ? ORDER BY bar, onset")
_THEMES = ("SELECT off_lo, actuator, role, confidence FROM tTheme WHERE movement = ? "
           "ORDER BY off_lo")
# The hygiene counters, in the order the passes run.
_HYGIENE_FIELDS: tuple[str, ...] = ("dropped_duplicate", "dropped_spacing",
                                    "dropped_near_entry", "dropped_in_sequence")


def _entry_bars(conn: sqlite3.Connection, *, movement: int,
                metre: tuple[int, int]) -> frozenset[int]:
    """The bars carrying an EXACT entry -- the population T2 rules on, at its own spelling."""
    bar = bar_length(metre=metre)
    rows = [(lo, actuator, role, confidence)
            for lo, actuator, role, confidence in conn.execute(_THEMES, (movement,))
            if role in POPULATION_ROLES]
    entries = entries_from_rows(rows=rows, runs=(), bar_length=bar)
    return frozenset(bar_of(off_lo=e.off_lo, bar_length=bar) for e in entries if e.exact)


def _one(conn: sqlite3.Connection, *, work: str, movement: int, piece: object) -> dict:
    """One movement: its raw cadence list, its cleaned one, the hygiene counts, the
    station of each survivor. `skip` names a movement that states no journey or no metre."""
    areas = conn.execute(_HOME, (movement,)).fetchall()
    metre = metre_or_refusal(conn, movement)
    if not areas or isinstance(metre, str):
        assert not isinstance(metre, str) or metre in METRE_REFUSALS, f"{work}: {metre}"
        return {"skip": metre if isinstance(metre, str) else "no_tKeyArea_rows"}
    rows = movement_cadences(
        home_key=areas[0][2],
        rows=conn.execute(_CADENCES, (movement, _CONFIDENCE_FLOOR)).fetchall())
    result = clean(rows=rows,
                   entry_bars=_entry_bars(conn, movement=movement, metre=metre),
                   runs=flat_runs(sequence_runs(piece, body_bars(piece),
                                                min_bars=SEQ_MIN_BARS)))
    journey = areas_from_rows(rows=areas)
    return {"skip": "", "raw": rows, "kept": list(result.kept),
            "hygiene": {name: getattr(result, name) for name in _HYGIENE_FIELDS},
            "stations": [(station_at(areas=journey, bar=bar), ctype)
                         for bar, ctype, _strength, _token in result.kept]}


def mine(*, db: Path, slice_name: str) -> dict:
    """Read the staged slice: each movement's raw cadence list and its cleaned one."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    by_work = works_to_movements(slice_movements(conn=conn, db=str(db), slice_name=slice_name))
    stamp = stamp_of(conn, str(db))
    decorated = load_decorated(Path(mined_dir(slice_name)) / "decorated")
    raw: list[tuple[str, list]] = []
    cleaned: list[tuple[str, list]] = []
    hygiene: Counter = Counter()
    stations: dict[str, Counter] = {name: Counter() for name in JOURNEY_STATIONS}
    skipped: list[tuple[str, str]] = []
    for work in sorted(by_work, key=work_sort_key):
        one = _one(conn, work=work, movement=by_work[work], piece=decorated[by_work[work]])
        if one["skip"]:
            skipped.append((work, one["skip"]))
            continue
        raw.append((work, one["raw"]))
        cleaned.append((work, one["kept"]))
        hygiene.update(one["hygiene"])
        for station, ctype in one["stations"]:
            stations[station][ctype] += 1
    conn.close()
    return {"stamp": stamp, "per_movement": raw, "cleaned_per_movement": cleaned,
            "hygiene": {name: hygiene[name] for name in _HYGIENE_FIELDS},
            "by_station": {name: dict(stations[name].most_common()) for name in JOURNEY_STATIONS},
            "skipped": skipped, "slice_name": slice_name, "n_works": len(by_work),
            "confidence_floor": _CONFIDENCE_FLOOR,
            "regenerate": _USAGE.replace("<name>", slice_name)}


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(required_flag(argv, "--db", usage=_USAGE))
    slice_name = required_flag(argv, "--slice", usage=_USAGE)
    result = mine(db=db, slice_name=slice_name)
    document = render(
        result=result, agg=aggregate(per_movement=result["per_movement"]),
        cleaned={"agg": aggregate(per_movement=result["cleaned_per_movement"]),
                 "hygiene": result["hygiene"], "by_station": result["by_station"],
                 "per_movement": result["cleaned_per_movement"]})
    out = os.path.join(mined_dir(slice_name), out_name())
    with open(out, "w", encoding="ascii", newline="\n") as handle:
        handle.write(document)
    print(f"{out}: {len(result['per_movement'])} mined, {len(result['skipped'])} skipped")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
