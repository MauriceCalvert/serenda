"""Mine a slice's BEAT VERTICALS: how often its two voices sound a perfect octave on the beat.

    python tools/research/mine_beat_verticals.py --db <canonical.db> --slice <name>

Writes `data/mined/<slice>/beat_verticals.yaml`: per movement the beat census and its
shares, pooled the p10/p50/p90 envelope over the works' OWN shares. That envelope is W4's
ceiling -- the rate Bach himself commits beat-level octaves at -- and it is a per-piece
distribution, never one mean, because a ceiling taken from a mean is a number no piece has.

Population: the movements of the slice with exactly TWO actuators. A slice bounded at four
actuators holds three- and four-part movements too; they are SKIPPED and counted, and the
artefact says which population the numbers are over. Census: `analysis.harmony.beat_verticals`.

A010: argv is read out here through `analysis.io.tool_args`; no `__main__` guard under
`src/` (check_a010). Both `--db` and `--slice` are REQUIRED (L021). The out path is DERIVED
from `analysis.io.paths.mined_dir`, never taken from argv.
"""
import os
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

from analysis.form.beat_grid import beat_grid
from analysis.form.sample_spread import per_work_spread
from analysis.harmony.beat_verticals import MOTIONS, census, shares, verticals
from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from analysis.io.mined_report import render_flow, render_head, render_mapping
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.movement_voices import (METRE_REFUSALS, mean_midi, metre_or_refusal,
                                         voice_rows)
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag
from theory.metre import bar_length

_OUT_NAME: str = "beat_verticals.yaml"
_USAGE: str = "python tools/research/mine_beat_verticals.py --db <canonical.db> --slice <name>"
# The census is a TWO-VOICE measurement: the interval between the two is the whole question.
_VOICES: int = 2
_SHARES: tuple[str, ...] = ("octave_share", "downbeat_octave_share", "consecutive_octave_share")


def _movement(conn: sqlite3.Connection, *, movement: int, metre: tuple[int, int]) -> dict:
    """One two-voice movement's census, its shares and the beat unit it was taken in."""
    voices = voice_rows(conn, movement)
    labels = sorted(voices, key=lambda label: mean_midi(voices[label]))
    end: Fraction = max(offset + duration
                        for rows in voices.values() for offset, duration, _m in rows)
    grid = beat_grid(metre=metre, end=end)
    bar: Fraction = bar_length(metre=metre)
    row = census(verts=verticals(upper=voices[labels[1]], lower=voices[labels[0]], grid=grid),
                 downbeats=frozenset(t for t in grid if t % bar == 0))
    return {"metre": list(metre), "beat": grid[1] - grid[0], "census": row,
            "shares": shares(row)}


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
        per_work[work] = _movement(conn, movement=movement, metre=metre)
    conn.close()
    return {"stamp": stamp, "per_work": per_work, "skipped": skipped,
            "slice_name": slice_name, "n_works": len(by_work)}


def _pooled(per_work: dict) -> dict:
    """The per-WORK envelope of each share; a work whose share is None is left out by name."""
    out: dict = {}
    for name in _SHARES:
        values = [d["shares"][name] for d in per_work.values() if d["shares"][name] is not None]
        out[name] = {"works": len(values),
                     "p10_p50_p90": [round(v, 4) for v in per_work_spread(values)]
                                    if values else []}
    return out


def render(*, result: dict) -> str:
    """The whole YAML document (hand-rolled; never yaml.dump)."""
    per_work: dict = result["per_work"]
    lines = render_head(
        rel_path=f"data/mined/{result['slice_name']}/{_OUT_NAME}",
        purpose=[
            "How often the two voices sound a perfect octave ON THE BEAT, per movement.",
            "The beat is the metre's own (quarter in 4/4 and 3/4, eighth in 3/8, dotted",
            "quarter in 9/8 and 12/8). A beat where either voice rests is OPEN and is",
            "counted apart, never folded into a denominator. A consecutive pair is two",
            "successive sounding beats both at interval class 0, split by what the voices",
            "did between them. Census: src/analysis/harmony/beat_verticals.py.",
        ],
        regenerate=_USAGE.replace("<name>", result["slice_name"]),
        stamp=result["stamp"],
        population={"slice": result["slice_name"], "works_in_slice": result["n_works"],
                    "measured": len(per_work), "skipped": len(result["skipped"]),
                    "voices": _VOICES},
        caveats=[
            "TWO-ACTUATOR movements only. A slice bounded at four actuators holds thicker "
            "textures; they are skipped with their actuator count, so the numbers are over "
            "the stated subset, not over the slice.",
            "An ACTUATOR is one producer of sound, not one line: where it sounds a double "
            "stop the TOP note is taken and the beat is counted in `polyphonic_beats`, so a "
            "reader can see how often the choice was made.",
            "`duration` is the corpus's stored inter-onset interval, gate-truncated where an "
            "actuator is polyphonic, so a held note can read as shorter than notated and its "
            "beats as open. These octave shares are therefore lower bounds.",
            "A share whose denominator is zero is written null and the work is left out of "
            "the pooled envelope by name. Nothing is divided by zero and nothing defaults.",
        ])
    lines += ["skipped:" + (" []" if not result["skipped"] else "")]
    lines += [f"  - {render_flow(row)}" for row in result["skipped"]]
    lines += ["pooled:"]
    lines += render_mapping(_pooled(per_work), indent=2)
    lines += ["per_work:"]
    for work, data in per_work.items():
        row = data["census"]
        lines += [f"  {work}:"]
        lines += render_mapping(
            {"metre": data["metre"], "beat_whole_notes": data["beat"],
             "census": {"beats": row.beats, "open_beats": row.open_beats,
                        "polyphonic_beats": row.polyphonic_beats,
                        "octave_beats": row.octave_beats, "fifth_beats": row.fifth_beats,
                        "downbeats": row.downbeats,
                        "downbeat_octaves": row.downbeat_octaves,
                        "consecutive_pairs": row.consecutive_pairs,
                        "consecutive_octaves": {name: row.consecutive_octaves[name]
                                                for name in MOTIONS}},
             "shares": {name: (None if data["shares"][name] is None
                               else round(data["shares"][name], 4)) for name in _SHARES}},
            indent=4)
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
