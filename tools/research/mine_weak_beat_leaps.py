"""Mine a slice's WEAK-beat dissonances struck against a held note: passing, or leapt in and out?

    python tools/research/mine_weak_beat_leaps.py --db <canonical.db> --slice <name>

Writes `data/mined/<slice>/weak_beat_leaps.yaml`: per movement the census, pooled the counts.

The question is W7's. The stretto certifier costs every weak-beat dissonance as 'passing' and fails
only the tritone; blind Bob refused a certified mirror stretto for a ninth leapt into and out of at
beat 3.5 over a held bass. If Bach almost never strikes a dissonance against a held note and leaves
it by leap as it came, the certifier is missing that condition; if he does it routinely (a chord
tone of an arpeggio over a pedal), it is not a rule.

Population: the slice's movements with exactly TWO actuators, as `mine_strong_beat_dissonance`
reads them. Census: `analysis.harmony.weak_beat_leaps`.

A010: argv is read out here through `analysis.io.tool_args`. Both `--db` and `--slice` are
REQUIRED (L021). The out path is DERIVED from `analysis.io.paths.mined_dir`, never argv.
"""
import os
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

from analysis.harmony.weak_beat_leaps import SHAPES, WeakCensus, census
from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from analysis.io.mined_report import render_flow, render_head, render_mapping
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.movement_voices import (METRE_REFUSALS, mean_midi, metre_or_refusal,
                                         voice_rows)
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag

_OUT_NAME: str = "weak_beat_leaps.yaml"
_USAGE: str = "python tools/research/mine_weak_beat_leaps.py --db <canonical.db> --slice <name>"
_VOICES: int = 2


def _movement(conn: sqlite3.Connection, *, movement: int, metre: tuple[int, int]) -> WeakCensus:
    """One two-voice movement's weak-beat census."""
    voices = voice_rows(conn, movement)
    labels = sorted(voices, key=lambda label: mean_midi(voices[label]))
    return census(upper=voices[labels[1]], lower=voices[labels[0]], metre=metre)


def mine(*, db: Path, slice_name: str) -> dict:
    """Read the staged slice and census every two-actuator movement in it."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    by_work = works_to_movements(slice_movements(conn=conn, db=str(db), slice_name=slice_name))
    stamp = stamp_of(conn, str(db))
    per_work: dict[str, dict] = {}
    skipped: list[list[object]] = []
    for work in sorted(by_work, key=work_sort_key):
        movement: int = by_work[work]
        metre = metre_or_refusal(conn, movement)
        if isinstance(metre, str):
            assert metre in METRE_REFUSALS, f"{work}: unknown metre refusal {metre!r}"
            skipped.append([work, metre])
            continue
        actuators: int = len(voice_rows(conn, movement))
        if actuators != _VOICES:
            skipped.append([work, "voices", actuators])
            continue
        per_work[work] = {"metre": list(metre),
                          "census": _movement(conn, movement=movement, metre=metre)}
    conn.close()
    return {"stamp": stamp, "per_work": per_work, "skipped": skipped,
            "slice_name": slice_name, "n_works": len(by_work)}


def _counts(row: WeakCensus) -> dict:
    """A census as the report's mapping."""
    return {"points": row.points, "shapes": {name: row.shapes[name] for name in SHAPES}}


def _totals(per_work: dict) -> dict:
    """The pooled counts over every measured work -- the raw n a ruling needs."""
    rows: list[WeakCensus] = [d["census"] for d in per_work.values()]
    points: int = sum(r.points for r in rows)
    shapes: dict[str, int] = {name: sum(r.shapes[name] for r in rows) for name in SHAPES}
    return {"points": points, "shapes": shapes,
            "leapt_share_of_readable": (None if not shapes["step"] + shapes["leapt"] else round(
                shapes["leapt"] / (shapes["step"] + shapes["leapt"]), 4))}


def render(*, result: dict) -> str:
    """The whole YAML document (hand-rolled; never yaml.dump)."""
    per_work: dict = result["per_work"]
    lines = render_head(
        rel_path=f"data/mined/{result['slice_name']}/{_OUT_NAME}",
        purpose=[
            "A WEAK-beat attack of one voice against a note the other voice HOLDS, forming a",
            "dissonance: is the struck note a step shape (passing, neighbour, appoggiatura,",
            "escape), or LEAPT into and out of? For W7 (the stretto certifier costs all of them",
            "as passing). Census: src/analysis/harmony/weak_beat_leaps.py.",
        ],
        regenerate=_USAGE.replace("<name>", result["slice_name"]),
        stamp=result["stamp"],
        population={"slice": result["slice_name"], "works_in_slice": result["n_works"],
                    "measured": len(per_work), "skipped": len(result["skipped"]),
                    "voices": _VOICES},
        caveats=[
            "TWO-ACTUATOR movements only, read as `mine_strong_beat_dissonance` reads them.",
            "`duration` is the stored inter-onset interval, truncated where a gate is held: a "
            "truncated hold reads as ended, so the points are a LOWER bound.",
            "`open` notes have no contiguous neighbour on a side (a rest or a truncation), so "
            "their motion cannot be read; they are counted apart, never folded into a share.",
        ])
    lines += ["skipped:" + (" []" if not result["skipped"] else "")]
    lines += [f"  - {render_flow(row)}" for row in result["skipped"]]
    lines += ["totals:"]
    lines += render_mapping(_totals(per_work), indent=2)
    lines += ["per_work:"]
    for work, data in per_work.items():
        lines += [f"  {work}:"]
        lines += render_mapping({"metre": data["metre"], **_counts(data["census"])}, indent=4)
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(required_flag(argv, "--db", usage=_USAGE))
    slice_name = required_flag(argv, "--slice", usage=_USAGE)
    result = mine(db=db, slice_name=slice_name)
    out = os.path.join(mined_dir(slice_name), _OUT_NAME)
    with open(out, "w", encoding="ascii", newline="\n") as handle:
        handle.write(render(result=result))
    print(f"{out}: {len(result['per_work'])} measured, {len(result['skipped'])} skipped")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
