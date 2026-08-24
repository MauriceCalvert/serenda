"""Mine the INTERIOR-CADENCE vocabulary of the Bach prelude slice.

    python tools/mine_prelude_cadence.py --db <canonical.db> --slice preludes

The corpus's stated interior cadences (`tCadence`, `is_final = 0`) over the SAME staged
population the journey was mined from, aggregated into the vocabulary the interior-cadence
confirmation design draws on (`docs/Tier3_Design/interior_cadence_confirmation.md` S5): the
type mix, the per-piece density, and which home-relative area earns a confirmation.

A010: argv is parsed by hand out here, outside `src/`. Both `--db` and `--slice` are REQUIRED
(L021). The out path is DERIVED from `analysis.io.paths.mined_dir`, never taken from argv.
Movements with no `tKeyArea` rows (no home to be relative to) are COUNTED and skipped, never
silently dropped; a movement with a home but no interior cadence is KEPT (an empty list is the
real datum that the corpus states no interior punctuation there).
"""
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis.harmony.cadence_mine import aggregate, movement_cadences   # noqa: E402
from analysis.harmony.cadence_mine_report import render, _OUT_NAME        # noqa: E402
from analysis.io.corpus_provenance import (                              # noqa: E402
    require_current_interpret, stamp_of, to_json,
)
from analysis.io.mined_slice import slice_movements                      # noqa: E402
from analysis.io.paths import mined_dir                                  # noqa: E402

# The confidence floor on a stated cadence. The staged prelude interior cadences run 0.55-0.90
# (median 0.75), so 0.5 keeps them all and still rejects an un-scored arrival; it is the floor,
# not a tuned knob. Stamped into the artifact header so a reader can weigh it.
_CONFIDENCE_FLOOR: float = 0.5

_HOME = "SELECT key FROM tKeyArea WHERE movement=? ORDER BY bar_lo, bar_hi LIMIT 1"
_CADENCES = ("SELECT bar, type, strength, key, confidence FROM tCadence "
             "WHERE movement=? AND is_final=0 AND confidence>=? ORDER BY bar, onset")


def _flag(argv: list[str], name: str) -> str:
    """The value after `--name`, or throw (L021)."""
    assert name in argv, (
        f"missing required argument {name}; usage: "
        f"python tools/mine_prelude_cadence.py --db <canonical.db> --slice <name>")
    idx: int = argv.index(name)
    assert idx + 1 < len(argv), f"{name} needs a value"
    return argv[idx + 1]


def mine(*, db: Path, slice_name: str) -> dict:
    """Read the staged slice, build each movement's interior-cadence list, keep everything the
    emitter needs. The DB work is confined here; the vocabulary maths is the pure core."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    works = slice_movements(conn=conn, db=str(db), slice_name=slice_name)
    stamp = to_json(stamp_of(conn, str(db)))

    per_movement: list[tuple[str, list]] = []
    skipped: list[tuple[str, str]] = []
    for movement in sorted(works):
        work = works[movement]
        home_row = conn.execute(_HOME, (movement,)).fetchone()
        if home_row is None:
            skipped.append((work, "no tKeyArea rows (metre refused)"))
            continue
        rows = conn.execute(_CADENCES, (movement, _CONFIDENCE_FLOOR)).fetchall()
        per_movement.append((work, movement_cadences(home_key=home_row[0], rows=rows)))
    conn.close()
    assert per_movement, f"no movement in slice {slice_name!r} yielded a home key"
    return {"stamp": stamp, "per_movement": per_movement, "skipped": skipped,
            "slice_name": slice_name, "n_works": len(works),
            "confidence_floor": _CONFIDENCE_FLOOR}


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(_flag(argv, "--db"))
    slice_name = _flag(argv, "--slice")
    result = mine(db=db, slice_name=slice_name)
    agg = aggregate(per_movement=result["per_movement"])
    out = Path(mined_dir(slice_name)) / _OUT_NAME
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(result=result, agg=agg), encoding="utf-8")
    print(f"{out}: {result['n_works']} works, {len(result['per_movement'])} mined, "
          f"{len(result['skipped'])} skipped; {agg['n_cadences']} interior cadences")
    for work, reason in result["skipped"]:
        print(f"  SKIPPED {work}: {reason}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
