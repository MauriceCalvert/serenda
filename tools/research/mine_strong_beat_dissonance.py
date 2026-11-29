"""Mine a slice's STRONG-BEAT DISSONANCE: does Bach prepare it, and how often (#0511)?

    python tools/research/mine_strong_beat_dissonance.py --db <canonical.db> --slice <name>

Writes `data/mined/<slice>/strong_beat_dissonance.yaml`: per movement the strong-beat census
and its shares, pooled the p10/p50/p90 envelope over the works' OWN shares.

The question is not decorative. `subject_generator.subject_dcp_stretto._check_verdict` rejects
a stretto offset OUTRIGHT for any 2nd, 4th, 7th or tritone on a strong beat, and a suspension
is a dissonance on a strong beat by definition -- so no certified stretto in any frame can
contain one, and blind Bob has refused four duetti in a row saying exactly that. If Bach sounds
strong-beat dissonance routinely and prepares it, the gate is not modelling his practice and
`_check_verdict` needs the preparation test `checker.piece_checker_dissonance` already
implements. If he does not, the gate stands and #0511 closes.

Population: the movements of the slice with exactly TWO actuators -- the interval between the
two voices is the whole question. Thicker movements are SKIPPED and counted. Census:
`analysis.harmony.strong_beat_dissonance`.

A010: argv is read out here through `analysis.io.tool_args`. Both `--db` and `--slice` are
REQUIRED (L021). The out path is DERIVED from `analysis.io.paths.mined_dir`, never argv.
"""
import os
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

from analysis.form.beat_grid import beat_grid
from analysis.form.sample_spread import per_work_spread
from analysis.harmony.strong_beat_dissonance import TREATMENTS, census, shares
from analysis.io.canonical_reader import load_movement
from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from analysis.io.mined_report import render_flow, render_head, render_mapping
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.movement_voices import (METRE_REFUSALS, mean_midi, metre_or_refusal,
                                         voice_rows)
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag
from theory.metre import is_strong_beat_onset

_OUT_NAME: str = "strong_beat_dissonance.yaml"
_USAGE: str = "python tools/research/mine_strong_beat_dissonance.py --db <canonical.db> --slice <name>"
# The census is a TWO-VOICE measurement: the interval between the two is the whole question.
_VOICES: int = 2
_SHARES: tuple[str, ...] = ("dissonant_share", "justified_share", "suspension_share")


def _doubt_ratio(conn: sqlite3.Connection, *, movement: int) -> "float | None":
    """What share of this movement's notes carry a truncated inter-onset interval. Reported
    because a truncated note reads as ATTACKED at the beat rather than sustained into it, so
    it can only cost a suspension, never invent one (`analysis.io.canonical_reader`)."""
    header = load_movement(conn, movement).header
    notes: int = int(header["notes"])
    return None if not notes else int(header["durationdoubt"]) / notes


def _movement(conn: sqlite3.Connection, *, movement: int, metre: tuple[int, int]) -> dict:
    """One two-voice movement's strong-beat census, its shares and its doubt ratio."""
    voices = voice_rows(conn, movement)
    labels = sorted(voices, key=lambda label: mean_midi(voices[label]))
    end: Fraction = max(offset + duration
                        for rows in voices.values() for offset, duration, _m in rows)
    strong = tuple(t for t in beat_grid(metre=metre, end=end)
                   if is_strong_beat_onset(t, metre))
    row = census(upper=voices[labels[1]], lower=voices[labels[0]], strong=strong)
    return {"metre": list(metre), "census": row, "shares": shares(row),
            "duration_doubt_share": _doubt_ratio(conn, movement=movement)}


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


def _totals(per_work: dict) -> dict:
    """The pooled COUNTS beside the envelope: a finding needs the raw n, not only a spread."""
    rows = [d["census"] for d in per_work.values()]
    return {"strong_beats": sum(r.strong_beats for r in rows),
            "open_beats": sum(r.open_beats for r in rows),
            "consonant": sum(r.consonant for r in rows),
            "dissonant": sum(r.dissonant for r in rows),
            "treatments": {name: sum(r.treatments[name] for r in rows)
                           for name in TREATMENTS}}


def render(*, result: dict) -> str:
    """The whole YAML document (hand-rolled; never yaml.dump)."""
    per_work: dict = result["per_work"]
    lines = render_head(
        rel_path=f"data/mined/{result['slice_name']}/{_OUT_NAME}",
        purpose=[
            "What the two voices sound on a STRONG beat, and whether a dissonance there",
            "is TREATED -- as a suspension, an appoggiatura or an accented passing",
            "tone, the three shapes of the system's own checker.piece_checker_dissonance,",
            "asked of Bach instead of of our output.",
            "Strong = theory.metre.is_strong_beat_onset: beats 1 and 3 of a 4/4 bar, the",
            "downbeat alone of a triple bar. A beat where either voice rests is OPEN and",
            "is counted apart, never folded into a denominator.",
            "Census: src/analysis/harmony/strong_beat_dissonance.py. For #0511.",
        ],
        regenerate=_USAGE.replace("<name>", result["slice_name"]),
        stamp=result["stamp"],
        population={"slice": result["slice_name"], "works_in_slice": result["n_works"],
                    "measured": len(per_work), "skipped": len(result["skipped"]),
                    "voices": _VOICES},
        caveats=[
            "TWO-ACTUATOR movements only. Thicker textures in the slice are skipped with "
            "their actuator count, so the numbers are over the stated subset.",
            "An ACTUATOR is one producer of sound, not one line: where it sounds a double "
            "stop the TOP note is taken and the beat is counted in `polyphonic_beats`.",
            "`duration` is the corpus's stored inter-onset interval, truncated where a gate "
            "is held. A truncated note reads as ATTACKED at the beat rather than sustained "
            "into it, which can only move a beat from SUSPENSION into APPOGGIATURA, never "
            "the other way; `duration_doubt_share` is each movement's own truncation rate, "
            "reported so that bound can be weighed.",
            "A dissonance is classed by the THREE SHAPES the checker's own "
            "`piece_checker_dissonance._justified_index` names -- SUSPENSION (sustained in, "
            "falling a step), APPOGGIATURA (attacked on the beat, falling a step) and "
            "PASSING (attacked, stepped into and out of) -- and by the better-justified of "
            "its two voices, because the checker clears a vertical when EITHER justifies it. "
            "Only the SUSPENSION is the figure the stretto gate would have had to admit as a "
            "sustain; the other two it refuses just as flatly.",
            "The checker's further exemptions -- its figuration gate below an eighth, its "
            "pedal rule, its arpeggiated tritone -- are NOT applied, so `unjustified` is an "
            "upper bound on what it would actually fault.",
            "A share whose denominator is zero is written null and the work is left out of "
            "the pooled envelope by name. Nothing is divided by zero and nothing defaults.",
        ])
    lines += ["skipped:" + (" []" if not result["skipped"] else "")]
    lines += [f"  - {render_flow(row)}" for row in result["skipped"]]
    lines += ["totals:"]
    lines += render_mapping(_totals(per_work), indent=2)
    lines += ["pooled:"]
    lines += render_mapping(_pooled(per_work), indent=2)
    lines += ["per_work:"]
    for work, data in per_work.items():
        row = data["census"]
        lines += [f"  {work}:"]
        lines += render_mapping(
            {"metre": data["metre"],
             "census": {"strong_beats": row.strong_beats, "open_beats": row.open_beats,
                        "polyphonic_beats": row.polyphonic_beats,
                        "consonant": row.consonant, "dissonant": row.dissonant,
                        "treatments": {name: row.treatments[name] for name in TREATMENTS}},
             "shares": {name: (None if data["shares"][name] is None
                               else round(data["shares"][name], 4)) for name in _SHARES},
             "duration_doubt_share": (None if data["duration_doubt_share"] is None
                                      else round(data["duration_doubt_share"], 4))},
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
