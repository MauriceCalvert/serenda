"""Mine the KEY-AREA JOURNEY alphabet of the Bach two-part inventions, PER HOME MODE.

    python tools/mine_invention_journey.py --db <canonical.db> --slice inventions

The invention route (composition_model.imitative.journey_labels) is keyed by home mode
(major/minor), so its dwell alphabet must be split the same way: a minor home's "III" is the
relative major, a major home's "vi" the relative minor -- different keys, different tokens. The
prelude mine (tools/mine_prelude_journey.py) aggregates all homes into one dwell dict, which the
prelude planner then filters by a hand-listed per-mode excursion alphabet; the invention wants
the mined RATE per mode instead, so this emits `key_area_dwell.{major,minor}`.

Reuses the pure core (src/analysis/harmony/journey_mine.py): `key_area_itinerary` builds the
home-relative, run-length-collapsed itinerary of one movement; this partitions the movements by
their FIRST area's mode and aggregates bars-weighted dwell within each partition. Only `tKeyArea`
is read -- the invention route needs the alphabet, not the prelude's functional-station bar
budget (its bar placement is the 35%/80% shape in key_planner_journey_shape, not a station mix).

A010: argv parsed by hand out here. Both `--db` and `--slice` are REQUIRED (L021). The out path
is DERIVED from `analysis.io.paths.mined_dir` -- a mine writes to its slice's staged directory.
"""
import sqlite3
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis.harmony.journey_mine import (                          # noqa: E402
    key_area_itinerary, parse_key,
)
from analysis.io.corpus_provenance import (                          # noqa: E402
    require_current_interpret, stamp_of, to_json,
)
from analysis.io.mined_slice import slice_movements                  # noqa: E402
from analysis.io.paths import mined_dir                              # noqa: E402

_OUT_NAME: str = "invention_journey.yaml"
_MODES: tuple[str, ...] = ("major", "minor")


def _flag(argv: list[str], name: str) -> str:
    """The value after `--name`, or throw (L021): a missing arg is a bug in the call."""
    assert name in argv, (
        f"missing required argument {name}; usage: "
        f"python tools/mine_invention_journey.py --db <canonical.db> --slice <name>")
    idx: int = argv.index(name)
    assert idx + 1 < len(argv), f"{name} needs a value"
    return argv[idx + 1]


def _read_areas(conn: sqlite3.Connection, movement: int):
    """The `tKeyArea` rows of one movement, in bar order: [(bar_lo, bar_hi, key), ...]."""
    return conn.execute(
        "SELECT bar_lo, bar_hi, key FROM tKeyArea WHERE movement=? ORDER BY bar_lo",
        (movement,)).fetchall()


def mine(*, db: Path, slice_name: str) -> dict:
    """Read the slice, build one home-relative itinerary per movement, partition by home mode."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    works = slice_movements(conn=conn, db=str(db), slice_name=slice_name)
    stamp = to_json(stamp_of(conn, str(db)))

    per_movement: list[dict] = []
    skipped: list[tuple[str, str]] = []
    for movement in sorted(works):
        areas = _read_areas(conn, movement)
        work = works[movement]
        if not areas:
            skipped.append((work, "no tKeyArea rows (metre refused)"))
            continue
        _home_pc, home_mode = parse_key(key=areas[0][2])
        per_movement.append({
            "movement": movement, "work": work,
            "home": areas[0][2], "home_mode": home_mode,
            "itinerary": key_area_itinerary(areas=areas),
        })
    conn.close()
    assert per_movement, f"no movement in slice {slice_name!r} yielded an itinerary"
    return {"stamp": stamp, "per_movement": per_movement, "skipped": skipped,
            "slice_name": slice_name, "n_works": len(works)}


def _dwell_by_mode(per_movement: list[dict]) -> dict[str, tuple[Counter, int, int]]:
    """Per home mode: (bars-weighted dwell Counter, total bars, movement count)."""
    out: dict[str, tuple[Counter, int, int]] = {}
    for mode in _MODES:
        members = [m for m in per_movement if m["home_mode"] == mode]
        dwell: Counter = Counter()
        for m in members:
            for token, bars in m["itinerary"]:
                dwell[token] += bars
        out[mode] = (dwell, sum(dwell.values()), len(members))
    return out


def _render(*, result: dict, by_mode: dict) -> str:
    """The whole YAML document, hand-rolled (S10.2 -- never yaml.dump)."""
    stamp = result["stamp"]
    pm = result["per_movement"]
    lines: list[str] = [
        f"# {mined_dir(result['slice_name'])}/{_OUT_NAME}".replace("\\", "/"),
        "# The KEY-AREA JOURNEY alphabet of the Bach two-part inventions, PER HOME MODE, for the",
        "# invention route (composition_model.imitative.journey_labels). Regenerable:",
        f"#   python tools/mine_invention_journey.py --slice {result['slice_name']}",
        "#",
        "# key_area tokens are HOME-RELATIVE romans (home = the FIRST key area), cased by the",
        "# area's own mode; consecutive duplicates run-length-collapsed with bars summed. 'share'",
        "# is the bars-weighted dwell within the home mode's movements. The invention route can",
        "# only realise tokens in planner.key_journey_resolver.ROMAN_OFFSETS; tokens outside it",
        "# (e.g. a major supertonic 'II') are mined and shown for honesty but the draw skips them.",
        "corpus:",
        f"  schema:      {stamp['schema']}",
        f"  db_label:    {stamp['db_label']}",
        "  derivations: [" + ", ".join(stamp["derivations"]) + "]",
        "population:",
        f"  slice:            {result['slice_name']}",
        f"  works_in_slice:   {result['n_works']}",
        f"  mined:            {len(pm)}",
        f"  major_movements:  {by_mode['major'][2]}",
        f"  minor_movements:  {by_mode['minor'][2]}",
    ]
    lines.append("skipped_movements:" + (" []" if not result["skipped"] else ""))
    for work, reason in result["skipped"]:
        lines.append(f"  - {{work: \"{work}\", reason: \"{reason}\"}}")
    lines.append("# bars-weighted dwell per home-relative key-area token, split by home mode.")
    lines.append("key_area_dwell:")
    for mode in _MODES:
        dwell, total, _n = by_mode[mode]
        lines.append(f"  {mode}:")
        for token, bars in dwell.most_common():
            lines.append(f'    "{token}": {{bars: {bars}, share: {bars / total:.4f}}}')
    lines.append("# every mined movement: home key + its collapsed key-area itinerary [token, bars].")
    lines.append("movements:")
    for m in sorted(pm, key=lambda r: r["work"]):
        itin = ", ".join(f'["{t}", {b}]' for t, b in m["itinerary"])
        lines.append(f'  "{m["work"]}": {{home: "{m["home"]}", mode: {m["home_mode"]}, '
                     f"itinerary: [{itin}]}}")
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(_flag(argv, "--db"))
    slice_name = _flag(argv, "--slice")
    result = mine(db=db, slice_name=slice_name)
    by_mode = _dwell_by_mode(result["per_movement"])
    out = Path(mined_dir(slice_name)) / _OUT_NAME
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(_render(result=result, by_mode=by_mode), encoding="utf-8")
    pm = result["per_movement"]
    print(f"{out}: {len(pm)} movements mined "
          f"({by_mode['major'][2]} major, {by_mode['minor'][2]} minor), "
          f"{len(result['skipped'])} skipped of {result['n_works']} in slice")
    for mode in _MODES:
        dwell, total, n = by_mode[mode]
        top = ", ".join(f"{t}={b}" for t, b in dwell.most_common(8))
        print(f"  {mode} ({n} mvts, {total} bars): {top}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
