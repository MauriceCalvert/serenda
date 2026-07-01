"""Load and resolve exordium recipe YAML files into concrete events."""

from fractions import Fraction
from pathlib import Path
from typing import Callable

import yaml

from common.domain import (
    ExordiumEvent,
    ExordiumEventSpec,
    ExordiumRecipe,
    GeneratedSubjectPair,
    ResolvedBrief,
)
from theory.harmony import answer_pitch_levels, compute_pitch_levels

from common.constants import _ROOT

EXORDIA_DIR: Path = _ROOT / "data" / "exordia"

VALID_MATERIALS: frozenset[str] = frozenset({
    "subject", "answer", "counter_subject", "counter_subject_2",
    "subject_inverted", "silent",
})

VALID_SYMBOLIC_ONSETS: frozenset[str] = frozenset({
    "0", "subject_end", "answer_end",
    "stretto_offset", "half_subject",
})


def load_recipe(
    name: str,
    exordia_dir: Path = EXORDIA_DIR,
) -> ExordiumRecipe:
    """Load an exordium recipe YAML file by name and return a validated ExordiumRecipe."""
    path: Path = exordia_dir / f"{name}.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Recipe file not found: {path}")

    with path.open(encoding="utf-8") as fh:
        data: dict = yaml.safe_load(fh)

    assert isinstance(data, dict), f"Recipe YAML must be a mapping, got {type(data).__name__}"

    # Validate name.
    file_name: str = data.get("name", "")
    assert file_name == name, (
        f"Recipe name mismatch: file contains name={file_name!r} but filename is {name!r}"
    )

    # Validate voice_count.
    vc_raw = data.get("voice_count")
    assert (
        isinstance(vc_raw, list)
        and len(vc_raw) == 2
        and all(isinstance(x, int) for x in vc_raw)
        and 1 <= vc_raw[0] <= vc_raw[1] <= 8
    ), f"voice_count must be [min, max] with 1 <= min <= max <= 8, got {vc_raw!r}"
    voice_count: tuple[int, int] = (vc_raw[0], vc_raw[1])

    # Validate events.
    events_raw = data.get("events")
    assert isinstance(events_raw, list) and len(events_raw) > 0, (
        "events must be a non-empty list"
    )

    seen_voice_onset: set[tuple[int, str]] = set()
    specs: list[ExordiumEventSpec] = []
    for i, ev in enumerate(events_raw):
        assert isinstance(ev, dict), f"events[{i}] must be a mapping"

        voice: int = ev.get("voice", -1)
        assert isinstance(voice, int) and voice >= 0, (
            f"events[{i}].voice must be a non-negative int, got {voice!r}"
        )

        material: str = ev.get("material", "")
        assert material in VALID_MATERIALS, (
            f"events[{i}].material={material!r} not in {sorted(VALID_MATERIALS)}"
        )

        onset: str = str(ev.get("onset", ""))
        if onset not in VALID_SYMBOLIC_ONSETS:
            # Try parsing as a Fraction string.
            _validate_fraction_string(onset=onset, index=i)

        key: tuple[int, str] = (voice, onset)
        assert key not in seen_voice_onset, (
            f"Duplicate (voice, onset) pair: voice={voice}, onset={onset!r}"
        )
        seen_voice_onset.add(key)

        specs.append(ExordiumEventSpec(voice=voice, material=material, onset=onset))

    return ExordiumRecipe(
        name=name,
        voice_count=voice_count,
        events=tuple(specs),
    )


def _validate_fraction_string(onset: str, index: int) -> None:
    """Assert that onset is a valid Fraction string."""
    parsed: Fraction = Fraction(onset)
    assert parsed >= 0, (
        f"events[{index}].onset={onset!r} parsed to negative fraction {parsed}"
    )


# Symbolic-onset rule table (A001: dispatch is data, not an if-chain). Each
# entry maps a recipe onset keyword to the pair-derived offset it resolves to;
# `stretto_offset` is handled separately because it asserts presence, and any
# string absent from the table is parsed as a literal Fraction.
_ONSET_RESOLVERS: dict[str, Callable[[GeneratedSubjectPair], Fraction]] = {
    "0": lambda pair: Fraction(0),
    "subject_end": lambda pair: sum(pair.subject_durations, Fraction(0)),
    "answer_end": lambda pair: (
        sum(pair.subject_durations, Fraction(0))
        + sum(pair.answer_durations, Fraction(0))
    ),
    "half_subject": lambda pair: sum(pair.subject_durations, Fraction(0)) / 2,
}


def resolve_onset(
    onset_str: str,
    pair: GeneratedSubjectPair,
) -> Fraction:
    """Resolve a symbolic onset string to a concrete Fraction."""
    if onset_str == "stretto_offset":
        assert pair.stretto_offset is not None, (
            "Recipe uses stretto_offset but pair.stretto_offset is None"
        )
        result: Fraction = pair.stretto_offset
    else:
        resolver: Callable[[GeneratedSubjectPair], Fraction] | None = (
            _ONSET_RESOLVERS.get(onset_str)
        )
        result = resolver(pair) if resolver is not None else Fraction(onset_str)

    assert result >= 0, f"Resolved onset is negative: {onset_str!r} -> {result}"
    return result


def resolve_material(
    material: str,
    pair: GeneratedSubjectPair,
) -> tuple[list[int], list[Fraction], list[int]]:
    """Return (degrees, durations, pitch_levels) for the given material."""
    assert material in VALID_MATERIALS, f"Unknown material: {material!r}"

    if material == "subject":
        return (
            list(pair.subject_degrees),
            list(pair.subject_durations),
            list(pair.subject_pitch_levels),
        )
    if material == "answer":
        return (
            list(pair.answer_degrees),
            list(pair.answer_durations),
            _answer_pitch_levels(pair=pair),
        )
    if material == "counter_subject":
        return (
            list(pair.cs1_degrees),
            list(pair.cs1_durations),
            list(pair.cs1_pitch_levels),
        )
    if material == "counter_subject_2":
        # The second counter-subject -- the third voice's line under the
        # subject's third entry (three_voice_texture.md). Generated only for a
        # voice_count >= 3 pair; a recipe that names it for a two-voice brief
        # is a recipe error, not a silent drop.
        assert pair.cs2_degrees is not None, (
            "recipe uses counter_subject_2 but the pair has no second "
            "counter-subject (cs2 is generated only for voice_count >= 3)"
        )
        assert pair.cs2_durations is not None and pair.cs2_pitch_levels is not None
        return (
            list(pair.cs2_degrees),
            list(pair.cs2_durations),
            list(pair.cs2_pitch_levels),
        )
    if material == "subject_inverted":
        inverted: list[int] = _invert_degrees(degrees=pair.subject_degrees)
        return (
            inverted,
            list(pair.subject_durations),
            compute_pitch_levels(degrees=inverted),
        )
    # material == "silent"
    return ([], [], [])


def _answer_pitch_levels(pair: GeneratedSubjectPair) -> list[int]:
    """The answer's realised contour, derived from the subject's (the
    shared authority lives in harmony.answer_pitch_levels, #0056)."""
    return answer_pitch_levels(
        subject_degrees=pair.subject_degrees,
        answer_degrees=pair.answer_degrees,
        subject_pitch_levels=pair.subject_pitch_levels,
    )


def _invert_degrees(degrees: list[int]) -> list[int]:
    """Mirror each degree around the first degree, wrapping to 1-7."""
    assert len(degrees) > 0, "Cannot invert empty degree sequence"
    pivot: int = degrees[0]
    result: list[int] = []
    for d in degrees:
        raw: int = 2 * pivot - d
        wrapped: int = ((raw - 1) % 7) + 1
        result.append(wrapped)
    return result


def resolve_recipe(
    recipe: ExordiumRecipe,
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> list[ExordiumEvent]:
    """Resolve all events in a recipe against the pair and brief."""
    assert recipe.voice_count[0] <= brief.voice_count <= recipe.voice_count[1], (
        f"voice_count {brief.voice_count} outside recipe range "
        f"[{recipe.voice_count[0]}, {recipe.voice_count[1]}]"
    )

    events: list[ExordiumEvent] = []
    for spec in recipe.events:
        assert spec.voice < brief.voice_count, (
            f"Event references voice {spec.voice} but brief has {brief.voice_count} voices"
        )
        onset: Fraction = resolve_onset(onset_str=spec.onset, pair=pair)
        degrees, durations, pitch_levels = resolve_material(
            material=spec.material, pair=pair,
        )
        events.append(ExordiumEvent(
            voice=spec.voice,
            material=spec.material,
            onset=onset,
            degrees=degrees,
            durations=durations,
            pitch_levels=pitch_levels,
        ))

    events.sort(key=lambda e: e.onset)
    return events
