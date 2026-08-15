"""Mine the HARMONIC JOURNEY vocabulary of Bach preludes (spine design S6.1/S6.2).

    python tools/mine_prelude_journey.py --db <canonical.db> --slice preludes

Two itineraries per prelude (`src/analysis/harmony/journey_mine.py`), aggregated into the
vocabulary the "planned harmonic journey" planner composes from:

  (a) the KEY-AREA itinerary  -- ordered tonicized areas as home-relative roman tokens + bars;
  (b) the FUNCTIONAL-STATION itinerary -- run-length-encoded `tHarmony.function` + whole-note
      span + the local degree of each station's opening root.

A010: argv is parsed by hand out here, outside `src/`. Both `--db` and `--slice` are REQUIRED
and throw when absent (L021); the out path is DERIVED from `analysis.io.paths.mined_dir`, never
taken from argv -- a mine writes to its slice's staged directory, not wherever a flag points.

`median_low` is the "typical" statistic throughout (a real member of the sample, never an
interpolated half-value). Movements with no `tKeyArea` rows (metre refused) are COUNTED and
skipped, never silently dropped.
"""
import sqlite3
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis.harmony.journey_mine import (                              # noqa: E402
    STATIONS, backbone, key_area_itinerary, station_itinerary, station_proportions,
)
from analysis.io.corpus_provenance import (                             # noqa: E402
    require_current_interpret, stamp_of, to_json,
)
from analysis.io.mined_slice import slice_movements                     # noqa: E402
from analysis.io.paths import mined_dir                                 # noqa: E402
from analysis.harmony.journey_mine_report import render, _OUT_NAME      # noqa: E402


def _flag(argv: list[str], name: str) -> str:
    """The value after `--name`, or throw. No defaults: a missing arg is a bug in the call, not
    a licence to guess (L021)."""
    assert name in argv, (
        f"missing required argument {name}; usage: "
        f"python tools/mine_prelude_journey.py --db <canonical.db> --slice <name>")
    idx: int = argv.index(name)
    assert idx + 1 < len(argv), f"{name} needs a value"
    return argv[idx + 1]


def _pctl(values: list[float], q: float) -> float:
    """The q-quantile by nearest-rank on the sorted sample -- a real member, no interpolation."""
    assert values, "percentile of an empty sample"
    ordered = sorted(values)
    rank: int = min(len(ordered) - 1, max(0, round(q * (len(ordered) - 1))))
    return ordered[rank]


def _read_movement(conn: sqlite3.Connection, movement: int):
    """(areas, harmony_rows) for one movement, straight off the two Tier-2 tables."""
    areas = conn.execute(
        "SELECT bar_lo, bar_hi, key FROM tKeyArea WHERE movement=? ORDER BY bar_lo",
        (movement,)).fetchall()
    rows = conn.execute(
        "SELECT onset, span, local_key, root_pc, function FROM tHarmony "
        "WHERE movement=? ORDER BY onset", (movement,)).fetchall()
    return areas, rows


def mine(*, db: Path, slice_name: str) -> dict:
    """Read the slice, build both itineraries per movement, aggregate. Returns everything the
    emitter needs; the DB work is confined here, the vocabulary maths is the pure core."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    works = slice_movements(conn=conn, db=str(db), slice_name=slice_name)
    stamp = to_json(stamp_of(conn, str(db)))

    per_movement: list[dict] = []
    skipped: list[tuple[str, str]] = []          # (work, reason)
    for movement in sorted(works):
        areas, rows = _read_movement(conn, movement)
        work = works[movement]
        if not areas:
            skipped.append((work, "no tKeyArea rows (metre refused)"))
            continue
        if not rows:
            skipped.append((work, "no tHarmony rows"))
            continue
        itinerary = key_area_itinerary(areas=areas)
        stations = station_itinerary(rows=rows)
        per_movement.append({
            "movement": movement,
            "work": work,
            "raw_areas": len(areas),
            "area_spans": [hi - lo + 1 for lo, hi, _key in areas],
            "itinerary": itinerary,
            "backbone": backbone(itinerary=itinerary),
            "proportions": station_proportions(stations=stations),
            "stations": stations,
        })
    conn.close()
    assert per_movement, f"no prelude in slice {slice_name!r} yielded an itinerary"
    return {"stamp": stamp, "per_movement": per_movement, "skipped": skipped,
            "slice_name": slice_name, "n_works": len(works)}


def _aggregate(per_movement: list[dict]) -> dict:
    """The vocabulary: shape frequencies, station bar-proportions, size statistics."""
    backbone_counts: Counter = Counter(tuple(m["backbone"]) for m in per_movement)
    itin_counts: Counter = Counter(
        tuple(t for t, _b in m["itinerary"]) for m in per_movement)

    # Bar-proportion per station-type, one value per movement -> median_low + p10/p90 spread.
    prop_stats: dict[str, dict] = {}
    for station in STATIONS:
        vals = [m["proportions"][station] for m in per_movement]
        prop_stats[station] = {
            "median_low": statistics.median_low(vals),
            "p10": _pctl(vals, 0.10), "p90": _pctl(vals, 0.90),
            "mean": sum(vals) / len(vals),
        }

    # Bars-weighted dwell per home-relative key-area token: does a prelude sit on ii/iv, or
    # only on I and V? Weight by bars so a long dwell counts for more than a passing touch.
    dwell: Counter = Counter()
    for m in per_movement:
        for token, bars in m["itinerary"]:
            dwell[token] += bars
    dwell_total: int = sum(dwell.values())

    # The local degree each station-type sits on -- validates the function labels.
    station_degrees: dict[str, Counter] = {s: Counter() for s in STATIONS}
    for m in per_movement:
        for function, _span, token in m["stations"]:
            station_degrees[function][token] += 1

    n_areas_rle = [len(m["itinerary"]) for m in per_movement]
    n_areas_raw = [m["raw_areas"] for m in per_movement]
    all_area_spans = [span for m in per_movement for span in m["area_spans"]]

    return {
        "backbone_counts": backbone_counts,
        "itin_counts": itin_counts,
        "prop_stats": prop_stats,
        "dwell": dwell, "dwell_total": dwell_total,
        "station_degrees": station_degrees,
        "size": {
            "n_areas_rle_median_low": statistics.median_low(n_areas_rle),
            "n_areas_rle_min": min(n_areas_rle), "n_areas_rle_max": max(n_areas_rle),
            "n_areas_raw_median_low": statistics.median_low(n_areas_raw),
            "bars_per_area_median_low": statistics.median_low(all_area_spans),
            "bars_per_area_min": min(all_area_spans),
            "bars_per_area_max": max(all_area_spans),
        },
    }


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(_flag(argv, "--db"))
    slice_name = _flag(argv, "--slice")
    result = mine(db=db, slice_name=slice_name)
    out = Path(mined_dir(slice_name)) / _OUT_NAME
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        render(result=result, agg=_aggregate(result["per_movement"])), encoding="utf-8")
    pm = result["per_movement"]
    print(f"{out}: {len(pm)} preludes mined, {len(result['skipped'])} skipped "
          f"of {result['n_works']} in slice")
    for work, reason in result["skipped"]:
        print(f"  SKIPPED {work}: {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
