# lawcheck: M008 analysis/reporting tool -- one function per statistic, read-then-report
"""Mine a slice's FOLLOWER-ONSET ALIGNMENT: would Bach's own lines pass the stretto gate?

    python tools/research/mine_stretto_alignment.py --db <canonical.db> --slice <name>

Writes `data/mined/<slice>/stretto_alignment.yaml`.

The question, and why it is not decorative. `subject_generator.subject_dcp_stretto.
_follower_onsets_aligned` refuses a stretto delay outright when any follower note is still
sounding at the leader's next attack -- syncopation -- or when a follower onset falls past
the leader's last onset. Measured over the committed library (`tools/research/probe_stretto_gate.py`)
that ONE gate refuses 88.5% of the 1-bar frame's candidate delays and **97.2% of the 2-bar
frame's**, before a single vertical is judged. Every account of the 2-bar frames' zero prizes
so far -- the double gate, the offset grid, the subject's harmonic span -- concerns gates that
see at most 3% of the delays.

So: two statistics, both against the SAME rule (`analysis.harmony.stretto_alignment`).

  texture   every two-actuator movement, each voice in turn as the follower: how its notes
            sit against the other's onset grid. A texture that straddles routinely is one the
            gate cannot certify at any delay.
  subject   Bach's own subject, delayed against a copy of ITSELF at each of its own note
            onsets within the half-span the offset walker allows -- exactly what the gate
            judges a swept subject on. How many of his delays does it admit?

The subject window is the opening voice's notes over the slice's MEASURED subject length
(`subject_length.yaml`, the ONSET series: the corpus's own head-to-answer distance is a
fallback for the length, not a subject boundary, so a work the onset method skipped is
skipped here too, by name).

Population: movements with exactly TWO actuators. Thicker ones are skipped and counted.

CAVEAT, stated because it runs one way: `Duration` is an inter-onset interval, so a note held
under a polyphonic stream reads SHORT (CLAUDE.md). A truncated note can only lose a straddle,
never invent one, so every straddle share below is a floor.

A010: argv is read through `analysis.io.tool_args`; `--db` and `--slice` are REQUIRED (L021),
and the out path is DERIVED from `analysis.io.paths.mined_dir`, never argv.
"""
import os
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.harmony.stretto_alignment import (ALIGNED, PLACEMENTS, REFUSALS,
                                                align_verdict, note_placements)
from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from analysis.io.mined_report import render_head, render_mapping
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.movement_voices import (METRE_REFUSALS, mean_midi, metre_or_refusal,
                                         voice_rows)
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag

_OUT_NAME: str = "stretto_alignment.yaml"
_LENGTH_NAME: str = "subject_length.yaml"
_USAGE: str = "python tools/research/mine_stretto_alignment.py --db <canonical.db> --slice <name>"
# The census is a TWO-VOICE measurement: the gate judges one line against another.
_VOICES: int = 2
_PLACEMENTS = PLACEMENTS


def _spans(rows: list[tuple[Fraction, Fraction, int]]) -> list[tuple[Fraction, Fraction]]:
    """A voice's notes as the (onset, end) spans the alignment rule reads."""
    return [(offset, offset + duration) for offset, duration, _midi in rows]


def _texture(voices: dict[str, list[tuple[Fraction, Fraction, int]]]) -> dict[str, int]:
    """How the movement's two voices sit against each other's onset grids, BOTH directions
    pooled: the gate does not fix which line leads, and neither does a stretto."""
    labels: list[str] = sorted(voices, key=lambda label: mean_midi(voices[label]))
    lower, upper = _spans(voices[labels[0]]), _spans(voices[labels[1]])
    a = note_placements(leader=lower, follower=upper)
    b = note_placements(leader=upper, follower=lower)
    return {name: a[name] + b[name] for name in _PLACEMENTS}


def _step_share(midis: list[int]) -> "float | None":
    """The share of a line's adjacent melodic intervals that are a diatonic STEP -- one or
    two semitones. Bob's "one conjunct step in ten notes" is this number, asked of Bach.
    Measured in SEMITONES because the corpus states pitch, not degree: a minor third is
    three semitones and never a step, so only the augmented second is misread, and there is
    none in these subjects."""
    if len(midis) < 2:
        return None
    moves: list[int] = [abs(b - a) for a, b in zip(midis, midis[1:])]
    return round(sum(1 for m in moves if m in (1, 2)) / len(moves), 4)


def _subject_midis(
    voices: dict[str, list[tuple[Fraction, Fraction, int]]], *, span: Fraction,
) -> list[int]:
    """The opening voice's pitches over its own subject window, in order."""
    opening = min(voices.values(), key=lambda rows: rows[0][0])
    start: Fraction = opening[0][0]
    return [midi for onset, _d, midi in opening if start <= onset < start + span]


def _subject_spans(
    voices: dict[str, list[tuple[Fraction, Fraction, int]]], *, span: Fraction,
) -> list[tuple[Fraction, Fraction]]:
    """The opening voice's subject as (onset, end) spans, measured from its FIRST attack over
    *span*. The final note is clipped to the span's end, so the line is exactly the length the
    corpus measured -- an unclipped tail would move both the leader's end and the half-span
    bound the offset walker applies."""
    opening: list[tuple[Fraction, Fraction, int]] = min(
        voices.values(), key=lambda rows: rows[0][0])
    start: Fraction = opening[0][0]
    stop: Fraction = start + span
    notes: list[tuple[Fraction, Fraction]] = [
        (onset - start, min(onset + duration, stop) - start)
        for onset, duration, _midi in opening if start <= onset < stop]
    assert notes, f"the opening voice sounds nothing in its own {span} subject window"
    return notes


def _subject_delays(notes: list[tuple[Fraction, Fraction]]) -> dict[str, object]:
    """Run the gate on the subject against a delayed copy of ITSELF at each of its own note
    onsets, bounded by the half-span tightness rule (`subject_dcp_stretto_offsets`)."""
    span: Fraction = notes[-1][1] - notes[0][0]
    onsets: list[Fraction] = [onset for onset, _end in notes][1:]
    verdicts: list[str] = [
        align_verdict(leader=notes,
                      follower=[(o + delay, e + delay) for o, e in notes])
        for delay in onsets if delay <= span / 2]
    values: list[Fraction] = sorted({e - o for o, e in notes})
    return {"notes": len(notes), "values": [str(v) for v in values],
            "distinct_values": len(values), "delays": len(verdicts),
            "admitted": sum(1 for v in verdicts if v == ALIGNED),
            "refusals": {name: verdicts.count(name) for name in REFUSALS}}


def _lengths(slice_name: str) -> dict[str, Fraction]:
    """The slice's MEASURED subject lengths: `subject_length.yaml`'s onset series. The theme
    series is deliberately NOT folded in -- it is a head-to-answer distance, which the artefact
    itself says is never a subject length."""
    path: str = os.path.join(mined_dir(slice_name), _LENGTH_NAME)
    assert os.path.isfile(path), (
        f"{path} is missing, so this slice states no measured subject length. Mine it first: "
        f"python tools/research/mine_subject_length.py --db <canonical.db> --slice {slice_name}")
    with open(path, encoding="utf-8") as handle:
        doc = yaml.load(handle, Loader=yaml.CSafeLoader)
    measured = doc.get("subjects_whole_notes") or {}
    assert measured, (
        f"{path} carries no `subjects_whole_notes`: the onset method measured no subject "
        f"length in this slice, so there is no subject to delay against itself")
    return {work: Fraction(value) for work, value in measured.items()}


def mine(*, db: Path, slice_name: str) -> dict:
    """Read the staged slice: the texture census on every two-actuator movement, and the
    subject self-delay on every work whose subject length the onset method measured."""
    assert db.is_file(), f"corpus DB not found: {db}"
    lengths: dict[str, Fraction] = _lengths(slice_name)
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
        voices = voice_rows(conn, movement)
        if len(voices) != _VOICES:
            skipped.append([work, "voices", len(voices)])
            continue
        row: dict = {"metre": list(metre), "texture": _texture(voices)}
        if work in lengths:
            row["subject"] = _subject_delays(
                _subject_spans(voices, span=lengths[work]))
            row["subject"]["step_share"] = _step_share(
                _subject_midis(voices, span=lengths[work]))
        per_work[work] = row
    conn.close()
    return {"stamp": stamp, "per_work": per_work, "skipped": skipped,
            "slice_name": slice_name, "n_works": len(by_work),
            "no_measured_length": sorted(set(per_work) - set(lengths))}


def _texture_totals(per_work: dict) -> dict:
    """The pooled placement counts and the straddle share over the slice's whole texture."""
    pooled: dict[str, int] = {
        name: sum(d["texture"][name] for d in per_work.values()) for name in _PLACEMENTS}
    judged: int = sum(pooled.values())
    pooled["straddle_share"] = None if not judged else round(pooled["straddle"] / judged, 4)
    pooled["off_grid_straddle_share"] = None if judged == pooled["on_grid"] else round(
        pooled["straddle"] / (judged - pooled["on_grid"]), 4)
    return pooled


def _subject_totals(per_work: dict) -> dict:
    """The pooled subject self-delay result: how many of Bach's own delays the gate admits,
    and how many of his subjects it admits at ANY delay."""
    rows = [d["subject"] for d in per_work.values() if "subject" in d]
    counts: list[int] = [r["distinct_values"] for r in rows]
    return {"works": len(rows),
            "distinct_note_values_per_subject": {
                n: counts.count(n) for n in sorted(set(counts))},
            "delays": sum(r["delays"] for r in rows),
            "admitted": sum(r["admitted"] for r in rows),
            "works_with_any_admitted": sum(1 for r in rows if r["admitted"]),
            "step_share_p50": None if not rows else round(sorted(
                r["step_share"] for r in rows if r["step_share"] is not None
            )[len(rows) // 2], 4),
            "refusals": {name: sum(r["refusals"][name] for r in rows) for name in REFUSALS}}


def render(*, result: dict) -> str:
    """The whole YAML document (hand-rolled; never yaml.dump)."""
    per_work: dict = result["per_work"]
    lines = render_head(
        rel_path=f"data/mined/{result['slice_name']}/{_OUT_NAME}",
        purpose=[
            "Would Bach's own lines pass the stretto certifier's FOLLOWER-ONSET gate?",
            "`texture` counts how each voice's notes sit against the other's onset grid,",
            "both directions pooled: on_grid, nested, STRADDLE (still sounding at the",
            "other's next attack -- the shape the gate refuses, and the shape a suspension",
            "needs), past_last_onset. `subject` runs the gate itself on each measured",
            "subject against a delayed copy of ITSELF, at its own note onsets within the",
            "half-span the offset walker allows -- exactly what a swept subject is judged",
            "on. Rule: src/analysis/harmony/stretto_alignment.py. For W7, #0511, #0519.",
        ],
        regenerate=_USAGE.replace("<name>", result["slice_name"]),
        stamp=result["stamp"],
        population={"slice": result["slice_name"], "works_in_slice": result["n_works"],
                    "measured": len(per_work), "skipped": len(result["skipped"]),
                    "voices": _VOICES,
                    "no_measured_subject_length": result["no_measured_length"]},
        caveats=[
            "TWO-ACTUATOR movements only. Thicker textures in the slice are skipped with "
            "their actuator count, so the numbers are over the stated subset.",
            "`duration` is the corpus's stored INTER-ONSET INTERVAL, truncated where a gate "
            "is held under a polyphonic stream. A truncated note reads SHORT, so it can "
            "only lose a straddle and never invent one: every straddle count here is a "
            "FLOOR, and the gate refuses Bach at least this often.",
            "A work with no ONSET-measured subject length carries no `subject` block and is "
            "named in `no_measured_subject_length`. The theme series is a head-to-answer "
            "distance, which subject_length.yaml itself says is never a subject length, so "
            "it is not substituted -- a missing measurement is reported, never filled.",
            "The subject's final note is CLIPPED to the measured span, so the leader's end "
            "and the half-span offset bound are the measured length and not a tail.",
            "No share here is a target (operator, 2026-09-19). They locate a gate; they do "
            "not set a dial.",
        ])
    lines += ["skipped:" + (" []" if not result["skipped"] else "")]
    lines += [f"  - [{', '.join(str(x) for x in row)}]" for row in result["skipped"]]
    lines += ["texture_totals:"]
    lines += render_mapping(_texture_totals(per_work), indent=2)
    lines += ["subject_totals:"]
    lines += render_mapping(_subject_totals(per_work), indent=2)
    lines += ["per_work:"]
    for work, data in per_work.items():
        lines += [f"  {work}:"]
        lines += render_mapping(
            {k: v for k, v in data.items()}, indent=4)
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
