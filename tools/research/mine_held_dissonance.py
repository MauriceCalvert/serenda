"""Mine a slice's HELD strong-beat dissonance: how long Bach holds one, and what it resolves onto.

    python tools/research/mine_held_dissonance.py --db <canonical.db> --slice <name>

Writes `data/mined/<slice>/held_dissonance.yaml`: per movement the held-dissonance census, and
pooled the counts, the resolution landings and the beat-to-step delays.

The question is W7's. The checker's suspension branch (`piece_checker_dissonance._justified_index`)
and the solver's law that mirrors it (`counterpoint.law_dissonance`) accept a dissonance held into
a strong beat whenever the held note's successor falls a step -- however late, onto whatever.
Blind Bob refused a certified subject pair whose fourth is held through both strong beats of a
bar and 'resolved' onto another fourth. If Bach never holds a dissonance to the next strong beat
and his suspensions land on consonances, the rule is missing two conditions he always meets.

Population: the slice's movements with exactly TWO actuators, as `mine_strong_beat_dissonance`
reads them (the upper actuator by mean pitch is the upper voice). Census:
`analysis.harmony.held_dissonance`.

A010: argv is read out here through `analysis.io.tool_args`. Both `--db` and `--slice` are
REQUIRED (L021). The out path is DERIVED from `analysis.io.paths.mined_dir`, never argv.
"""
import os
import sqlite3
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

from analysis.form.beat_grid import beat_grid
from analysis.harmony.held_dissonance import LANDINGS, HeldCensus, census
from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from analysis.io.mined_report import render_flow, render_head, render_mapping
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.movement_voices import (METRE_REFUSALS, mean_midi, metre_or_refusal,
                                         voice_rows)
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag
from theory.metre import is_strong_beat_onset

_OUT_NAME: str = "held_dissonance.yaml"
_USAGE: str = "python tools/research/mine_held_dissonance.py --db <canonical.db> --slice <name>"
_VOICES: int = 2


def _movement(conn: sqlite3.Connection, *, movement: int, metre: tuple[int, int]) -> HeldCensus:
    """One two-voice movement's held-dissonance census."""
    voices = voice_rows(conn, movement)
    labels = sorted(voices, key=lambda label: mean_midi(voices[label]))
    end: Fraction = max(offset + duration
                        for rows in voices.values() for offset, duration, _m in rows)
    strong = tuple(t for t in beat_grid(metre=metre, end=end)
                   if is_strong_beat_onset(t, metre))
    return census(upper=voices[labels[1]], lower=voices[labels[0]], strong=strong)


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


def _counts(row: HeldCensus) -> dict:
    """A census as the report's mapping; delays as a {whole-note delay: count} histogram."""
    return {"held": row.held, "spans": row.spans, "suspensions": row.suspensions,
            "landing": {name: row.landing[name] for name in LANDINGS}, "late": row.late,
            "delays": {str(d): n for d, n in sorted(Counter(row.delays).items())}}


def _totals(per_work: dict) -> dict:
    """The pooled counts over every measured work -- the raw n a ruling needs."""
    rows: list[HeldCensus] = [d["census"] for d in per_work.values()]
    delays: Counter = Counter(d for r in rows for d in r.delays)
    return {"held": sum(r.held for r in rows), "spans": sum(r.spans for r in rows),
            "suspensions": sum(r.suspensions for r in rows),
            "landing": {name: sum(r.landing[name] for r in rows) for name in LANDINGS},
            "late": sum(r.late for r in rows),
            "delays": {str(d): n for d, n in sorted(delays.items())},
            "spanning_works": [w for w, d in per_work.items() if d["census"].spans]}


def render(*, result: dict) -> str:
    """The whole YAML document (hand-rolled; never yaml.dump)."""
    per_work: dict = result["per_work"]
    lines = render_head(
        rel_path=f"data/mined/{result['slice_name']}/{_OUT_NAME}",
        purpose=[
            "A dissonance HELD into a strong beat (one voice attacked before the beat):",
            "does Bach keep it to the NEXT strong beat (`spans`: the same two notes still",
            "sounding, nothing struck between), and what does a SUSPENSION's falling step",
            "land on against the other voice (`landing`), and when (`late`: at or after",
            "the next strong beat; `delays`: beat to step, in whole notes)?",
            "Census: src/analysis/harmony/held_dissonance.py. For W7 (the suspension rule).",
        ],
        regenerate=_USAGE.replace("<name>", result["slice_name"]),
        stamp=result["stamp"],
        population={"slice": result["slice_name"], "works_in_slice": result["n_works"],
                    "measured": len(per_work), "skipped": len(result["skipped"]),
                    "voices": _VOICES},
        caveats=[
            "TWO-ACTUATOR movements only, read as `mine_strong_beat_dissonance` reads them.",
            "`duration` is the stored inter-onset interval, truncated where a gate is held: a "
            "truncated note reads as struck rather than held, so `held` and `spans` are LOWER "
            "bounds, and a truncated suspension is not counted as one.",
            "A suspension is counted once per SUSPENDING voice: a beat where both held notes "
            "fall a step counts twice in `suspensions`, once in `held`.",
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
