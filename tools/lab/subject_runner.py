"""Generate subject-pair candidates inside a shadow tree; emit JSON.

Invoked by lab_core.audition_batch as a subprocess:
    python tools/lab/subject_runner.py <args.json>
with cwd at the shadow root. Since v1.3 N6 the D013/R015 pair gate
lives INSIDE generate() (ruling B), so every candidate returned here
is piece-clean by construction and is exactly the pair a full compose
with the same brief/seed/overrides uses. Per seed: generate, score,
and render the canonical statement alignment (subject above CS,
octave-normalised so the subject starts in C4..B4) as audition notes.
"""

from __future__ import annotations

import json
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

import mido

_SHADOW_ROOT: Path = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(_SHADOW_ROOT / "src"))

import driver  # noqa: E402
from brief.brief_resolver import resolve  # noqa: E402
from common.domain import GeneratedSubjectPair, ResolvedBrief  # noqa: E402
from subject_generator import subject_scorer  # noqa: E402
from subject_generator.generate import generate  # noqa: E402
from subject_generator.harmony import (  # noqa: E402
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)
from subject_generator.metre import bar_length  # noqa: E402

# Statement-alignment anchor octaves (the gate's checking convention);
# playback then transposes whole octaves so the subject starts C4..B4.
_SUBJECT_ANCHOR_OCTAVE: int = 5
_CS_ANCHOR_OCTAVE: int = 4
_LISTEN_LOW: int = 60   # C4 — subject first note lands in [C4, C5)
_LISTEN_SPAN: int = 12


def _statement_notes(pair: GeneratedSubjectPair) -> list[dict]:
    """The pair's canonical statement alignment as playable notes,
    octave-normalised for listening (both voices shift equally, so
    every interval the gate judged is preserved)."""
    root_pc, mode = parse_key(key=pair.home_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    notes: list[dict] = []
    for voice, degrees, durations, pls, anchor_oct in (
        (0, pair.subject_degrees, pair.subject_durations,
         pair.subject_pitch_levels, _SUBJECT_ANCHOR_OCTAVE),
        (1, pair.cs1_degrees, pair.cs1_durations, pair.cs1_pitch_levels,
         _CS_ANCHOR_OCTAVE),
    ):
        base_pos: int = anchor_oct * 7 + (degrees[0] - 1)
        onset: Fraction = Fraction(0)
        for degree, dur, pl in zip(degrees, durations, pls):
            pos: int = base_pos + pl - pls[0]
            midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
            notes.append({
                "onset": float(onset),
                "duration": float(dur),
                "midi": midi,
                "voice": voice,
                "degree": degree,
            })
            onset += dur
    first_subject: int = next(n["midi"] for n in notes if n["voice"] == 0)
    shift: int = -12 * ((first_subject - _LISTEN_LOW) // _LISTEN_SPAN)
    for n in notes:
        n["midi"] += shift
    notes.sort(key=lambda n: (n["onset"], n["voice"]))
    return notes


def _pair_payload(pair: GeneratedSubjectPair) -> dict:
    """Canonical, hashable serialization of the pair's musical content."""
    return {
        "subject_degrees": list(pair.subject_degrees),
        "subject_durations": [str(d) for d in pair.subject_durations],
        "subject_pitch_levels": list(pair.subject_pitch_levels),
        "answer_degrees": list(pair.answer_degrees),
        "answer_durations": [str(d) for d in pair.answer_durations],
        "answer_type": pair.answer_type,
        "cs1_degrees": list(pair.cs1_degrees),
        "cs1_durations": [str(d) for d in pair.cs1_durations],
        "cs1_pitch_levels": list(pair.cs1_pitch_levels),
        "cs1_transform": pair.cs1_transform,
        "home_key": pair.home_key,
        "metre": list(pair.metre),
        "kopfmotiv_end": int(pair.zones.kopfmotiv_end),
        # Phase S S1: the head gesture that seeded the kopfmotiv;
        # None unless gesture_pool_bias is non-zero.
        "gesture": pair.gesture,
    }


_TICKS_PER_QUARTER: int = 480
_MIDI_PROGRAM_HARPSICHORD: int = 6
_VOICE_VELOCITY: dict[int, int] = {0: 80, 1: 64}


def _write_audition_mid(
    notes: list[dict],
    tempo_bpm: int,
    path: Path,
) -> None:
    """Audition statement as a .mid for server-side HQ rendering."""
    mid = mido.MidiFile(type=1, ticks_per_beat=_TICKS_PER_QUARTER)
    tempo_track = mido.MidiTrack()
    tempo_track.append(mido.MetaMessage(
        "set_tempo", tempo=60_000_000 // tempo_bpm, time=0,
    ))
    mid.tracks.append(tempo_track)
    for voice in sorted({n["voice"] for n in notes}):
        events: list[tuple[int, int, mido.Message]] = [(0, -1, mido.Message(
            "program_change", channel=voice,
            program=_MIDI_PROGRAM_HARPSICHORD, time=0,
        ))]
        for n in (x for x in notes if x["voice"] == voice):
            on: int = round(n["onset"] * 4 * _TICKS_PER_QUARTER)
            off: int = round((n["onset"] + n["duration"]) * 4 * _TICKS_PER_QUARTER)
            events.append((on, 0, mido.Message(
                "note_on", channel=voice, note=n["midi"],
                velocity=_VOICE_VELOCITY[voice], time=0,
            )))
            events.append((off, 1, mido.Message(
                "note_off", channel=voice, note=n["midi"], velocity=0, time=0,
            )))
        events.sort(key=lambda e: (e[0], e[1]))
        track = mido.MidiTrack()
        clock: int = 0
        for tick, _, msg in events:
            msg.time = tick - clock
            clock = tick
            track.append(msg)
        mid.tracks.append(track)
    mid.save(str(path))


def _one_seed(brief_dict: dict, seed: int) -> dict:
    seed_brief: dict = dict(brief_dict)
    seed_brief["seed"] = int(seed)
    brief: ResolvedBrief = resolve(
        genres_dir=driver.GENRES_DIR,
        affects_dir=driver.AFFECTS_DIR,
        brief=seed_brief,
    )
    # The generator is defensively asserted throughout (including its
    # internal "no piece-clean pair in 30 attempts"); a seed that trips
    # an assert must surface as a failed candidate, not kill the whole
    # strip — hence the one deliberate except in this tool.
    try:
        pair: GeneratedSubjectPair = generate(brief=brief)
    except AssertionError as exc:
        return {"seed": seed, "ok": False, "error": str(exc).splitlines()[0][:200]}
    score = subject_scorer.score(pair=pair, brief=brief)
    bl: Fraction = bar_length(metre=pair.metre)
    total: Fraction = sum(pair.subject_durations, Fraction(0))
    return {
        "seed": seed,
        "ok": True,
        "home_key": pair.home_key,
        "metre": list(pair.metre),
        "bars": float(total / bl),
        "pair": _pair_payload(pair=pair),
        "scores": {
            "overall": score.overall,
            "stretto_viability": score.stretto_viability,
            "inversion_consonance": score.inversion_consonance,
            "tonal_answer_compat": score.tonal_answer_compat,
            "cell_independence": score.cell_independence,
            "melodic_quality": score.melodic_quality,
            "cell_sequenceability": score.cell_sequenceability,
            "genre_type": score.genre_type,
        },
        # v1.3 N6: generate() applies the D013/R015 gate internally —
        # every returned pair is piece-clean by construction.
        "gate": {"clean": True, "reasons": []},
        "audition_notes": _statement_notes(pair=pair),
    }


def _one_seed_task(task: tuple[dict, int]) -> dict:
    """Pool worker: each seed is an independent, deterministic generate, so
    the candidate is identical to the sequential path. Top-level (not a
    lambda) so it is importable by spawned workers on Windows."""
    brief_dict, seed = task
    return _one_seed(brief_dict=brief_dict, seed=seed)


def main() -> int:
    logging.basicConfig(
        level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s",
    )
    assert len(sys.argv) == 2, "usage: subject_runner.py <args.json>"
    args: dict = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    mid_dir: Path = Path(args["mid_dir"])
    mid_dir.mkdir(parents=True, exist_ok=True)
    tempo_bpm: int = int(args.get("tempo_bpm", 96))
    # Each seed's generate() is independent and deterministic, so run the
    # batch in separate processes (CP-SAT is single-threaded per solve and
    # the orchestration is GIL-bound; only processes use the cores). The
    # fast mid-writing stays here, in seed order, after the solves return;
    # pool.map preserves order so the candidate strip is unchanged.
    seeds: list[int] = list(args["seeds"])
    tasks: list[tuple[dict, int]] = [(args["brief"], seed) for seed in seeds]
    workers: int = max(1, min(len(tasks), os.cpu_count() or 1))
    if workers == 1 or len(tasks) == 1:
        results: list[dict] = [_one_seed_task(task) for task in tasks]
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_one_seed_task, tasks))
    candidates: list[dict] = []
    for c in results:
        seed = c["seed"]
        if c["ok"]:
            mid_tmp: Path = mid_dir / f"tmp-{seed}.mid"
            _write_audition_mid(
                notes=c["audition_notes"], tempo_bpm=tempo_bpm, path=mid_tmp,
            )
            c["mid_tmp"] = mid_tmp.name
            subj_tmp: Path = mid_dir / f"tmp-{seed}-s.mid"
            _write_audition_mid(
                notes=[n for n in c["audition_notes"] if n["voice"] == 0],
                tempo_bpm=tempo_bpm, path=subj_tmp,
            )
            c["mid_tmp_subject"] = subj_tmp.name
        candidates.append(c)
    Path(args["result_path"]).write_text(
        json.dumps({"candidates": candidates}), encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
