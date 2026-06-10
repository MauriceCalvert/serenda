"""Vertical slice spike: all three subjects, one statement entry each, two voices, MIDI out.

Purpose: force every layer to connect and expose assumption gaps before
the full codebase is committed.  This script is NOT production code.
Hard-coded plan; no Planner is involved.

Run from the serenda root:
    python validation/spike.py

Output: output/spike_subject09.mid, output/spike_subject17.mid, output/spike_subject19.mid
"""

import logging
import math
from fractions import Fraction
from pathlib import Path

import yaml

from src.entry_renderer import render_entry
from src.midi_writer import write_midi
from src.common.domain import (
    EntrySpec,
    Instrument,
    Note,
    Scoring,
    SubjectPair,
)

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger(__name__)

DATA_DIR = Path("data")
OUTPUT_DIR = Path("output")
SUBJECT_FILES: list[Path] = [
    DATA_DIR / "subjects" / "subject09.yaml",
    DATA_DIR / "subjects" / "subject17.yaml",
    DATA_DIR / "subjects" / "subject19.yaml",
]

TEMPO_BPM: int = 80

VOICE_0_REGISTER: tuple[int, int] = (60, 84)
VOICE_1_REGISTER: tuple[int, int] = (36, 60)


def bar_length_from_metre(numerator: int, denominator: int) -> Fraction:
    """Compute bar length in whole-note units from a time signature."""
    return Fraction(numerator, denominator) * 4


def load_subject_pair(path: Path) -> tuple[SubjectPair, tuple[int, int]]:
    """Load SubjectPair and metre from YAML file."""
    assert path.exists(), f"Subject file not found: {path}"
    with open(path, encoding="utf-8") as fh:
        raw = yaml.safe_load(fh)
    def to_fracs(lst: list) -> list[Fraction]:
        return [Fraction(s) for s in lst]
    def skeleton_from_raw(raw_skel: list) -> list[tuple[Fraction, int]]:
        return [(Fraction(row[0]), int(row[1])) for row in raw_skel]
    def mutations_from_raw(raw_mut: list) -> list[tuple[int, int]]:
        return [(int(m[0]), int(m[1])) for m in raw_mut]
    def stretto_from_raw(raw_st: list) -> list[tuple[Fraction, float]]:
        return [(Fraction(s[0]), float(s[1])) for s in raw_st]
    metre: tuple[int, int] = (int(raw["metre"][0]), int(raw["metre"][1]))
    bar_length = bar_length_from_metre(numerator=metre[0], denominator=metre[1])
    cs2_degrees = raw.get("cs2_degrees")
    cs2_durations_raw = raw.get("cs2_durations")
    cs2_skel_raw = raw.get("cs2_skeleton")
    pair = SubjectPair(
        subject_degrees=list(raw["subject_degrees"]),
        subject_durations=to_fracs(raw["subject_durations"]),
        cs_degrees=list(raw["cs_degrees"]),
        cs_durations=to_fracs(raw["cs_durations"]),
        bar_length=bar_length,
        inversion_interval=int(raw["inversion_interval"]),
        skeleton=skeleton_from_raw(raw["skeleton"]),
        harmonic_annotation=list(raw["harmonic_annotation"]),
        tonal_answer_mutations=mutations_from_raw(raw["tonal_answer_mutations"]),
        answer_type=str(raw["answer_type"]),
        stretto_offsets=stretto_from_raw(raw.get("stretto_offsets", [])),
        cs2_degrees=list(cs2_degrees) if cs2_degrees else None,
        cs2_durations=to_fracs(cs2_durations_raw) if cs2_durations_raw else None,
        cs2_inversion_interval=int(raw["cs2_inversion_interval"]) if raw.get("cs2_inversion_interval") else None,
        cs2_skeleton=skeleton_from_raw(cs2_skel_raw) if cs2_skel_raw else None,
    )
    return pair, metre


def make_scoring() -> Scoring:
    """Hard-coded two-voice keyboard scoring."""
    harpsichord = Instrument(
        name="harpsichord",
        sounding_low=29,
        sounding_high=89,
        written_low=29,
        written_high=89,
        transposition=0,
        monophonic=False,
    )
    return Scoring(
        assignments={0: harpsichord, 1: harpsichord},
        preferences={0: "high", 1: "low"},
    )


def make_entry_spec(pair: SubjectPair) -> EntrySpec:
    """Hard-coded statement entry at bar 1 in C major."""
    entry_bars = math.ceil(sum(pair.subject_durations) / pair.bar_length)
    return EntrySpec(
        bar=1,
        local_key="C",
        lead_voice=0,
        treatment="statement",
        register={
            0: VOICE_0_REGISTER,
            1: VOICE_1_REGISTER,
        },
        delay=None,
        entry_bars=entry_bars,
    )


def run_spike(subject_file: Path, scoring: Scoring) -> bool:
    """Run the spike for one subject file. Returns True on success."""
    stem = subject_file.stem
    output_file = OUTPUT_DIR / f"spike_{stem}.mid"
    logger.info("=== %s ===", stem)
    try:
        pair, metre = load_subject_pair(path=subject_file)
        logger.info(
            "  Subject: %d notes, CS: %d notes, bar_length=%s",
            len(pair.subject_degrees),
            len(pair.cs_degrees),
            pair.bar_length,
        )
        spec = make_entry_spec(pair=pair)
        logger.info("  entry_bars=%d", spec.entry_bars)
        prior_notes: dict[int, Note] = {}
        notes = render_entry(
            spec=spec,
            pair=pair,
            scoring=scoring,
            is_answer=False,
            prior_notes=prior_notes,
        )
        logger.info("  Rendered %d notes", len(notes))
        for note in sorted(notes, key=lambda n: (n.onset, n.voice)):
            logger.info(
                "    voice=%d onset=%-6s dur=%-6s pitch=%d degree=%d",
                note.voice,
                note.onset,
                note.duration,
                note.pitch,
                note.degree,
            )
        write_midi(
            notes=notes,
            scoring=scoring,
            tempo=TEMPO_BPM,
            metre=metre,
            path=output_file,
        )
        logger.info("  Written to %s", output_file)
        return True
    except Exception as exc:
        logger.error("  FAILED: %s", exc)
        return False


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    scoring = make_scoring()
    results: dict[str, bool] = {}
    for subject_file in SUBJECT_FILES:
        results[subject_file.stem] = run_spike(
            subject_file=subject_file,
            scoring=scoring,
        )
    logger.info("=== Summary ===")
    for stem, ok in results.items():
        logger.info("  %s: %s", stem, "PASS" if ok else "FAIL")
    if not all(results.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
