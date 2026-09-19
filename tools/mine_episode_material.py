"""Mine a slice's EPISODE MATERIAL: what each voice quotes, and how the texture breathes.

    python tools/mine_episode_material.py --db <canonical.db> --slice <name>

Writes `data/mined/<slice>/episode_material.yaml`: per episode which of head / tail /
countersubject / free each voice carries, whether it sits inside a detected sequence, how
many of its bars the two voices mirror rhythmically, and whether one voice HOLDS while the
other attacks -- W6's alphabet and its release rate. Reads: `analysis.form.episode_material`.

The three materials come from the movement's own opening: the SUBJECT is voice A's notes in
`[tA, tA + L)` with `L` the subject length T1 measured, its HEAD the first six notes and its
TAIL the rest; the COUNTERSUBJECT is voice A's notes under the answer, `[tA + L, tA + 2L)`.
A movement with no stated subject length is counted out by name -- there is nothing to match
its episodes against.

Population: two-actuator movements with `tTheme` episode rows. A thicker texture is skipped
with its actuator count.

A010: argv is read out here through `analysis.io.tool_args`; no `__main__` guard under
`src/` (check_a010). Both `--db` and `--slice` are REQUIRED (L021). The out path is DERIVED
from `analysis.io.paths.mined_dir`, never taken from argv.
"""
import os
import sqlite3
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

import yaml

from analysis.device.detect_devices import body_bars
from analysis.device.detect_seq import SEQ_MIN_BARS
from analysis.device.detect_seq_runs import flat_runs, sequence_runs
from analysis.device.discovery_io import load_decorated
from analysis.form.beat_grid import as_fraction
from analysis.form.episode_material import MATERIAL, EpisodeRead, intervals, read_episode
from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from analysis.io.mined_report import render_flow, render_head, render_mapping
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.movement_voices import (METRE_REFUSALS, mean_midi, metre_or_refusal,
                                         voice_rows)
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag

_OUT_NAME: str = "episode_material.yaml"
_USAGE: str = "python tools/mine_episode_material.py --db <canonical.db> --slice <name>"
_VOICES: int = 2
# `interpret_theme.HEAD` is five intervals, so the head is the subject's first six notes.
_HEAD_NOTES: int = 6
_EPISODES = ("SELECT off_lo, off_hi FROM tTheme WHERE movement = ? AND role = 'episode' "
             "ORDER BY off_lo")


def _lengths(slice_name: str) -> dict[str, Fraction]:
    """T1's subject length per work: the onset measurement, else the corpus's own."""
    path = Path(mined_dir(slice_name)) / "subject_length.yaml"
    assert path.is_file(), (
        f"missing {path}: run tools/mine_subject_length.py --slice {slice_name} first -- an "
        f"episode is matched against its own movement's subject")
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    out: dict[str, Fraction] = {}
    for work, value in (doc.get("theme_entry_whole_notes") or {}).items():
        if not (doc.get("theme_entry_overlaps_head") or {}).get(work, False):
            out[work] = Fraction(str(value))
    out.update({work: Fraction(str(value))
                for work, value in (doc.get("subjects_whole_notes") or {}).items()})
    return {work: length for work, length in out.items() if length > 0}


def _material(voices: dict, labels: list[str], length: Fraction) -> dict[str, tuple[int, ...]]:
    """The three motifs, as directed-interval sequences, off the movement's own opening."""
    lead = min(voices, key=lambda label: voices[label][0][0])
    start: Fraction = voices[lead][0][0]
    subject = [row for row in voices[lead] if start <= row[0] < start + length]
    answer = [row for row in voices[lead]
              if start + length <= row[0] < start + 2 * length]
    return {"head": intervals(subject[:_HEAD_NOTES]),
            "tail": intervals(subject[_HEAD_NOTES - 1:]),
            "countersubject": intervals(answer)}


def _movement(conn: sqlite3.Connection, *, movement: int, metre: tuple[int, int],
              length: Fraction, piece: object) -> list[EpisodeRead]:
    """Every stated episode of one two-voice movement, read."""
    voices = voice_rows(conn, movement)
    labels = sorted(voices, key=lambda label: mean_midi(voices[label]))
    runs = flat_runs(sequence_runs(piece, body_bars(piece), min_bars=SEQ_MIN_BARS))
    material = _material(voices, labels, length)
    return [read_episode(span=(as_fraction(lo), as_fraction(hi)),
                         voices=(voices[labels[1]], voices[labels[0]]),
                         material=material, runs=runs, metre=metre)
            for lo, hi in conn.execute(_EPISODES, (movement,)) if hi > lo]


def mine(*, db: Path, slice_name: str) -> dict:
    """Read the staged slice and read every stated episode of its two-voice movements."""
    assert db.is_file(), f"corpus DB not found: {db}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    by_work = works_to_movements(slice_movements(conn=conn, db=str(db), slice_name=slice_name))
    stamp = stamp_of(conn, str(db))
    decorated = load_decorated(Path(mined_dir(slice_name)) / "decorated")
    lengths = _lengths(slice_name)
    per_work: dict[str, list[EpisodeRead]] = {}
    skipped: list[list[object]] = []
    for work in sorted(by_work, key=work_sort_key):
        movement: int = by_work[work]
        metre = metre_or_refusal(conn, movement)
        actuators: int = len(voice_rows(conn, movement))
        if isinstance(metre, str) or actuators != _VOICES or work not in lengths:
            assert not isinstance(metre, str) or metre in METRE_REFUSALS, f"{work}: {metre}"
            skipped.append([work, metre if isinstance(metre, str)
                            else "voices" if actuators != _VOICES else "no_subject_length"])
            continue
        per_work[work] = _movement(conn, movement=movement, metre=metre,
                                   length=lengths[work], piece=decorated[movement])
    conn.close()
    return {"stamp": stamp, "per_work": per_work, "skipped": skipped,
            "slice_name": slice_name, "n_works": len(by_work)}


def _pooled(per_work: dict) -> dict:
    """The shares W6 reads: material per voice, in-sequence, mirroring, the release rate."""
    reads: list[EpisodeRead] = [row for rows in per_work.values() for row in rows]
    assert reads, "no episode in this slice; the corpus states none, or the population is wrong"
    steps: Counter = Counter(step for row in reads for step in row.held_bass_steps)
    bars: int = sum(row.bars_counted for row in reads)
    beats: int = sum(row.beats_counted for row in reads)
    return {
        "episodes": len(reads),
        "upper_material": {name: sum(1 for row in reads if row.upper == name)
                           for name in MATERIAL},
        "lower_material": {name: sum(1 for row in reads if row.lower == name)
                           for name in MATERIAL},
        "in_sequence": sum(1 for row in reads if row.in_sequence),
        "held_episodes": sum(1 for row in reads if row.held),
        "mirrored_bar_share": (round(sum(row.mirrored_bars for row in reads) / bars, 4)
                               if bars else None),
        "held_beat_share": (round(sum(row.held_beats for row in reads) / beats, 4)
                            if beats else None),
        "held_bass_steps": {step: steps[step] for step in sorted(steps)},
    }


def render(*, result: dict) -> str:
    """The whole YAML document (hand-rolled; never yaml.dump)."""
    per_work: dict = result["per_work"]
    lines = render_head(
        rel_path=f"data/mined/{result['slice_name']}/{_OUT_NAME}",
        purpose=[
            "Every stated episode of the slice's two-voice movements: which of head / tail /",
            "countersubject / free each voice quotes (exact directed-interval match over a",
            "sliding window), whether the episode sits inside a detected sequence, how many",
            "of its bars the two voices mirror rhythmically, and whether one voice HOLDS",
            "while the other attacks. Core: src/analysis/form/episode_material.py.",
        ],
        regenerate=_USAGE.replace("<name>", result["slice_name"]),
        stamp=result["stamp"],
        population={"slice": result["slice_name"], "works_in_slice": result["n_works"],
                    "measured": len(per_work), "skipped": len(result["skipped"]),
                    "voices": _VOICES},
        caveats=[
            "`head` IS ZERO BY CONSTRUCTION and must not be read as a finding: the corpus "
            "defines an episode as the ABSENCE of the head from the whole texture, so an "
            "exact head restatement inside one is excluded before this mine sees it. The "
            "informative column is `tail`.",
            "`free` means the voice quotes NONE of the three motifs at an exact directed"
            "-interval match, in SEMITONES. Bach's episodes spin the subject through "
            "DIATONIC sequence, which shifts semitone intervals, so a diatonically "
            "transposed quotation reads free here. The free share is an upper bound on free "
            "writing, and a large one; a diatonic matcher is W6's to specify, not this "
            "mine's to invent.",
            "The three motifs are cut from the movement's own opening by the subject length "
            "T1 measured; a movement T1 could not measure is counted out by name.",
            "`held_bass_steps` are SIGNED SEMITONES, not diatonic steps: a diatonic step "
            "needs the local key, which this core is not given and must not guess.",
            "The episode spans are the corpus's own `tTheme` episode rows -- the absence of "
            "the head from the whole texture -- not a segmentation this mine performs.",
        ])
    lines += ["skipped:" + (" []" if not result["skipped"] else "")]
    lines += [f"  - {render_flow(row)}" for row in result["skipped"]]
    lines += ["pooled:"]
    lines += render_mapping(_pooled(per_work), indent=2)
    lines += ["per_work:"]
    for work, reads in per_work.items():
        lines += [f"  {work}:" + (" []" if not reads else "")]
        lines += [
            "    - " + render_flow(
                {"bars": row.bars, "upper": row.upper, "lower": row.lower,
                 "in_sequence": row.in_sequence,
                 "mirrored_bars": [row.mirrored_bars, row.bars_counted],
                 "held_beats": [row.held_beats, row.beats_counted],
                 "held_bass_steps": list(row.held_bass_steps)})
            for row in reads]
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
