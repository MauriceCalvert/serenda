"""Generate subject-pair candidates inside a shadow tree; emit JSON.

Invoked by lab_core.audition_batch as a subprocess:
    python tools/lab/subject_runner.py <args.json>
with cwd at the shadow root. For each requested seed it runs the raw
generator once (no driver retry stride), scores the pair, runs the
driver's piece-clean pair gate, and renders the canonical statement
alignment (subject above CS, the same anchoring the driver's gate
uses) as audition notes.

A gate-clean candidate is exactly the pair a full compose with the
same brief/seed/overrides would use (the driver's attempt loop accepts
attempt 0); gate-rejected candidates are auditionable but a compose
would substitute a different pair.
"""

from __future__ import annotations

import json
import logging
import sys
from fractions import Fraction
from pathlib import Path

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

# Statement-alignment anchor octaves; MUST match driver._pair_statement_faults.
_SUBJECT_ANCHOR_OCTAVE: int = 5
_CS_ANCHOR_OCTAVE: int = 4


def _statement_notes(pair: GeneratedSubjectPair) -> list[dict]:
    """The pair's canonical statement alignment as playable notes."""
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
    notes.sort(key=lambda n: (n["onset"], n["voice"]))
    return notes


def _gate(pair: GeneratedSubjectPair, brief: ResolvedBrief) -> dict:
    """The driver's D013/R015 pair gate, verbatim semantics."""
    reasons: list[str] = []
    subject_span: int = (
        max(pair.subject_pitch_levels) - min(pair.subject_pitch_levels)
    )
    cs_span: int = max(pair.cs1_pitch_levels) - min(pair.cs1_pitch_levels)
    if max(subject_span, cs_span) > driver.MAX_LINE_SPAN_DIATONIC:
        reasons.append(
            f"line span {max(subject_span, cs_span)} > "
            f"{driver.MAX_LINE_SPAN_DIATONIC} (texture cannot stay coupled)"
        )
    for key in driver._pair_gate_keys(brief=brief):
        for fault in driver._pair_statement_faults(pair=pair, key=key):
            reasons.append(f"{fault.kind} in {key} at {float(fault.onset):.2f}")
    return {"clean": not reasons, "reasons": reasons}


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
    }


def _one_seed(brief_dict: dict, seed: int) -> dict:
    seed_brief: dict = dict(brief_dict)
    seed_brief["seed"] = int(seed)
    brief: ResolvedBrief = resolve(
        genres_dir=driver.GENRES_DIR,
        affects_dir=driver.AFFECTS_DIR,
        brief=seed_brief,
    )
    # The generator is defensively asserted throughout; a seed that
    # trips an assert must surface as a failed candidate, not kill the
    # whole strip — hence the one deliberate except in this tool.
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
        "gate": _gate(pair=pair, brief=brief),
        "audition_notes": _statement_notes(pair=pair),
    }


def main() -> int:
    logging.basicConfig(
        level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s",
    )
    assert len(sys.argv) == 2, "usage: subject_runner.py <args.json>"
    args: dict = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    candidates: list[dict] = [
        _one_seed(brief_dict=args["brief"], seed=seed) for seed in args["seeds"]
    ]
    Path(args["result_path"]).write_text(
        json.dumps({"candidates": candidates}), encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
