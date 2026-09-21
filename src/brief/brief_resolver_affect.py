"""Load the affect file, parse its fields, and validate them.

Extracted verbatim from brief_resolver.resolve (M008 size split): the affect
load, field parse (including the interval vocabulary), and range/membership
validation. brief_resolver re-imports resolve_affect.

The affect file's key set is CLOSED at both levels (#0397, extending #0380's ruling to the affect
files): `load_affect_data` is the one read every affect reader goes through, and it refuses a key no
reader reads -- a misspelling like `contuor:`, which used to ride through as the default `mixed` --
naming the file, the block and the legal set (L021).
"""

from dataclasses import dataclass, fields
from pathlib import Path

import yaml

from common.domain import IntervalVocabulary
from planner.tempo_terms import tempo_term_names

VALID_CHROMATICISM: frozenset = frozenset({"none", "chromatic_passing", "augmented_sixth"})
VALID_RHYTHMIC_ARCH: frozenset = frozenset({"running", "dotted", "suspensive", "mixed"})
VALID_MODES: frozenset = frozenset({"major", "minor"})
VALID_CONTOURS: frozenset = frozenset({"arch", "ascending", "descending", "mixed"})

# The legal top-level affect keys, one set per reader (#0397). `_parse_affect` reads the fields the
# ResolvedBrief carries (`contour` and `tempo_term` optional); `load_affect_data` reads the block.
# PARSED IS NOT CONSUMED. Four of these reach the ResolvedBrief and stop there -- `notes_per_bar`,
# `contour`, `sequenceability_weight` and the whole `interval_vocabulary` block shape no note, and
# their only further read is `brief_dump`'s projection into the `.brief` plus #0506's
# recorded-vs-derived check over `brief_keys.RECORDED_KEYS`. They stay legal because this parser
# reads them; whether they should exist at all is #0440, awaiting an operator ruling (retire the
# four, or wire one to a live generator). Do not infer from this set that a key steers anything.
_READ_BY_PARSER: frozenset[str] = frozenset({
    "mode", "rhythmic_archetype", "notes_per_bar", "contour", "tempo_term", "sequenceability_weight",
    "key_set", "interval_vocabulary",
})
# driver_scoring.resolve_tension_curve: the arc when the brief names no `tension_curve` (v1_plan ruling 4).
_READ_BY_TENSION_CURVE: frozenset[str] = frozenset({"default_tension_curve"})
# Read by no production reader: only the lab's toolbar (tools/lab/lab_core.meta) keys its affect menu off
# it, so it is not provably unread and stays legal. `key_character` was read by nothing at all and was
# removed from the eight files (#0397).
_READ_BY_LAB: frozenset[str] = frozenset({"name"})
AFFECT_KEYS: frozenset[str] = _READ_BY_PARSER | _READ_BY_TENSION_CURVE | _READ_BY_LAB
# The nested `interval_vocabulary:` block: exactly the IntervalVocabulary `_parse_affect` builds from it.
INTERVAL_VOCABULARY_KEYS: frozenset[str] = frozenset(field.name for field in fields(IntervalVocabulary))


@dataclass(frozen=True)
class AffectResolution:
    """The affect-derived values resolve threads into the ResolvedBrief."""

    mode: str
    rhythmic_archetype: str
    notes_per_bar_raw: list
    contour: str
    tempo_term: str | None
    sequenceability_weight: float
    key_set: list
    interval_vocabulary: IntervalVocabulary


def _assert_declared(*, mapping: dict, legal: frozenset[str], where: str) -> None:
    """Refuse a key `legal` does not declare (#0397): a misspelling, or a field no reader reads."""
    undeclared: list[str] = sorted(str(k) for k in set(mapping) - legal)
    assert not undeclared, (
        f"{where} sets undeclared key(s) {undeclared} -- a misspelling, or a field nothing reads. "
        f"The keys it may carry: {sorted(legal)}; fix the affect file"
    )


def load_affect_data(*, affects_dir: Path, affect_name: str) -> dict:
    """The one validated read of the affect YAML for affect_name, shared by every affect reader (#0397):
    a mapping carrying an `interval_vocabulary:` mapping, with every key at both levels declared. The
    values are each reader's own checks."""
    affect_path: Path = affects_dir / f"{affect_name.lower()}.yaml"
    if not affect_path.exists():
        raise FileNotFoundError(affect_path)
    with affect_path.open(encoding="utf-8") as fh:
        affect_data: object = yaml.safe_load(fh)
    where: str = f"affect file {affect_path.name}"
    assert isinstance(affect_data, dict), (
        f"{where} must be a YAML mapping of affect keys, got {type(affect_data).__name__}; "
        f"fix the affect file"
    )
    _assert_declared(mapping=affect_data, legal=AFFECT_KEYS, where=where)
    vocabulary: object = affect_data.get("interval_vocabulary")
    assert isinstance(vocabulary, dict), (
        f"{where} must carry an `interval_vocabulary:` mapping of {sorted(INTERVAL_VOCABULARY_KEYS)}, "
        f"got {vocabulary!r}; fix the affect file"
    )
    _assert_declared(mapping=vocabulary, legal=INTERVAL_VOCABULARY_KEYS,
                     where=f"{where}, block `interval_vocabulary:`,")
    return affect_data


def _parse_affect(*, affect_data: dict, affect_name: str) -> AffectResolution:
    """Parse the affect fields into an AffectResolution (pre-validation)."""
    mode = affect_data["mode"]
    rhythmic_archetype = affect_data["rhythmic_archetype"]
    notes_per_bar_raw = affect_data["notes_per_bar"]
    contour = affect_data.get("contour", "mixed")

    # Affect-sourced tempo character (finding #0065). Absent OR an explicit
    # null is first-class -- it means "leave the score unmarked" (the urtext
    # invention). A present value must be one of the closed term set; a typo is
    # a hard error, not a silent fallback (the affect YAML is untrusted
    # external data). The bpm is derived from this below, in the planner.
    tempo_term_raw = affect_data.get("tempo_term")
    if tempo_term_raw is not None and tempo_term_raw not in tempo_term_names():
        raise ValueError(
            f"affect {affect_name!r} tempo_term must be null or one of "
            f"{sorted(tempo_term_names())}, got {tempo_term_raw!r}; "
            f"fix the affect file"
        )
    tempo_term: str | None = tempo_term_raw
    sequenceability_weight = float(affect_data["sequenceability_weight"])
    key_set = affect_data["key_set"]
    iv = affect_data["interval_vocabulary"]
    assert "min_characteristic_leap_semitones" in iv, (
        f"affect {affect_name!r} missing interval_vocabulary."
        f"min_characteristic_leap_semitones"
    )
    interval_vocabulary = IntervalVocabulary(
        step_bias=float(iv["step_bias"]),
        max_leap_semitones=int(iv["max_leap_semitones"]),
        ascending_bias=float(iv["ascending_bias"]),
        chromaticism=iv["chromaticism"],
        min_characteristic_leap_semitones=int(iv["min_characteristic_leap_semitones"]),
    )

    # Gesture admission is not affect-gated: the #0027 allow-list was removed
    # (composer_gesture_steering.md 2.1, design doc retired at 6d27e2b8), and the
    # soft gesture-pool bias / congruence steer that replaced it went with the
    # kopfmotiv engine (128812bf). A subject's head now comes from the counterpoint
    # head-class schedule (counterpoint.gesture_class) or its committed library row;
    # the brief carries no allowed_gestures.
    return AffectResolution(
        mode=mode,
        rhythmic_archetype=rhythmic_archetype,
        notes_per_bar_raw=notes_per_bar_raw,
        contour=contour,
        tempo_term=tempo_term,
        sequenceability_weight=sequenceability_weight,
        key_set=key_set,
        interval_vocabulary=interval_vocabulary,
    )


def _validate_affect(*, affect: AffectResolution) -> None:
    """Validate the parsed affect fields (membership and range constraints)."""
    mode = affect.mode
    notes_per_bar_raw = affect.notes_per_bar_raw
    contour = affect.contour
    rhythmic_archetype = affect.rhythmic_archetype
    sequenceability_weight = affect.sequenceability_weight
    interval_vocabulary = affect.interval_vocabulary
    if mode not in VALID_MODES:
        raise ValueError(f"affect mode must be in {VALID_MODES}, got {mode!r}")
    if (
        not isinstance(notes_per_bar_raw, list)
        or len(notes_per_bar_raw) != 2
        or not all(isinstance(x, int) and x > 0 for x in notes_per_bar_raw)
        or notes_per_bar_raw[1] < notes_per_bar_raw[0]
    ):
        raise ValueError(
            f"notes_per_bar must be [min, max] of two positive ints with max >= min, "
            f"got {notes_per_bar_raw!r}"
        )
    if contour not in VALID_CONTOURS:
        raise ValueError(
            f"contour must be in {VALID_CONTOURS}, got {contour!r}"
        )
    if rhythmic_archetype not in VALID_RHYTHMIC_ARCH:
        raise ValueError(
            f"rhythmic_archetype must be in {VALID_RHYTHMIC_ARCH}, got {rhythmic_archetype!r}"
        )
    if not 0.0 <= sequenceability_weight <= 1.0:
        raise ValueError(
            f"sequenceability_weight must be in [0.0, 1.0], got {sequenceability_weight!r}"
        )
    if not 0.0 <= interval_vocabulary.step_bias <= 1.0:
        raise ValueError(
            f"step_bias must be in [0.0, 1.0], got {interval_vocabulary.step_bias!r}"
        )
    if not 0.0 <= interval_vocabulary.ascending_bias <= 1.0:
        raise ValueError(
            f"ascending_bias must be in [0.0, 1.0], got {interval_vocabulary.ascending_bias!r}"
        )
    if interval_vocabulary.chromaticism not in VALID_CHROMATICISM:
        raise ValueError(
            f"chromaticism must be in {VALID_CHROMATICISM}, got {interval_vocabulary.chromaticism!r}"
        )


def resolve_affect(*, affects_dir: Path, affect_name: str) -> AffectResolution:
    """Load, parse, and validate the affect file for affect_name."""
    affect_data = load_affect_data(affects_dir=affects_dir, affect_name=affect_name)
    affect = _parse_affect(affect_data=affect_data, affect_name=affect_name)
    _validate_affect(affect=affect)
    return affect
