"""Load the affect file, parse its fields, and validate them.

Extracted verbatim from brief_resolver.resolve (M008 size split): the affect
load, field parse, and range/membership validation. brief_resolver re-imports
resolve_affect.

The affect file's key set is CLOSED (#0397, extending #0380's ruling to the affect files):
`load_affect_data` is the one read every affect reader goes through, and it refuses a key no reader
reads -- a misspelling like `mods:` for `mode:` -- naming the file and the legal set (L021).

Four keys left this set on the operator's 2026-09-21 ruling (#0440): `contour`, `notes_per_bar`,
`sequenceability_weight` and the whole `interval_vocabulary:` block were parsed, validated, carried
onto the ResolvedBrief and read by no planner, realizer or checker. They are gone from the affect
files, from the brief and from here. What the affect still STEERS is unchanged and is the whole of
the set below: `mode` and `key_set` (the journey), `tempo_term` (the bpm), `rhythmic_archetype`
(composition_model/base.py) and `default_tension_curve` (the arc).
"""

from dataclasses import dataclass
from pathlib import Path

import yaml

from planner.tempo_terms import tempo_term_names

VALID_RHYTHMIC_ARCH: frozenset = frozenset({"running", "dotted", "suspensive", "mixed"})
VALID_MODES: frozenset = frozenset({"major", "minor"})

# The legal top-level affect keys, one set per reader (#0397). `_parse_affect` reads the fields the
# ResolvedBrief carries (`tempo_term` optional). Every key here is consumed by a live reader; a key
# that stops being read leaves this set and the eight files in the same commit (#0375, #0397, #0440).
_READ_BY_PARSER: frozenset[str] = frozenset({
    "mode", "rhythmic_archetype", "tempo_term", "key_set",
})
# driver_scoring.resolve_tension_curve: the arc when the brief names no `tension_curve` (v1_plan ruling 4).
_READ_BY_TENSION_CURVE: frozenset[str] = frozenset({"default_tension_curve"})
# Read by no production reader: only the lab's toolbar (tools/lab/lab_core.meta) keys its affect menu off
# it, so it is not provably unread and stays legal. `key_character` was read by nothing at all and was
# removed from the eight files (#0397).
_READ_BY_LAB: frozenset[str] = frozenset({"name"})
AFFECT_KEYS: frozenset[str] = _READ_BY_PARSER | _READ_BY_TENSION_CURVE | _READ_BY_LAB


@dataclass(frozen=True)
class AffectResolution:
    """The affect-derived values resolve threads into the ResolvedBrief."""

    mode: str
    rhythmic_archetype: str
    tempo_term: str | None
    key_set: list


def _assert_declared(*, mapping: dict, legal: frozenset[str], where: str) -> None:
    """Refuse a key `legal` does not declare (#0397): a misspelling, or a field no reader reads."""
    undeclared: list[str] = sorted(str(k) for k in set(mapping) - legal)
    assert not undeclared, (
        f"{where} sets undeclared key(s) {undeclared} -- a misspelling, or a field nothing reads. "
        f"The keys it may carry: {sorted(legal)}; fix the affect file"
    )


def load_affect_data(*, affects_dir: Path, affect_name: str) -> dict:
    """The one validated read of the affect YAML for affect_name, shared by every affect reader (#0397):
    a mapping with every key declared. The values are each reader's own checks."""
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
    return affect_data


def _parse_affect(*, affect_data: dict, affect_name: str) -> AffectResolution:
    """Parse the affect fields into an AffectResolution (pre-validation)."""
    mode = affect_data["mode"]
    rhythmic_archetype = affect_data["rhythmic_archetype"]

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
    key_set = affect_data["key_set"]

    # Gesture admission is not affect-gated: the #0027 allow-list was removed
    # (composer_gesture_steering.md 2.1, design doc retired at 6d27e2b8), and the
    # soft gesture-pool bias / congruence steer that replaced it went with the
    # kopfmotiv engine (128812bf). A subject's head now comes from the counterpoint
    # head-class schedule (counterpoint.gesture_class) or its committed library row;
    # the brief carries no allowed_gestures.
    return AffectResolution(
        mode=mode,
        rhythmic_archetype=rhythmic_archetype,
        tempo_term=tempo_term,
        key_set=key_set,
    )


def _validate_affect(*, affect: AffectResolution) -> None:
    """Validate the parsed affect fields (membership constraints)."""
    mode = affect.mode
    rhythmic_archetype = affect.rhythmic_archetype
    if mode not in VALID_MODES:
        raise ValueError(f"affect mode must be in {VALID_MODES}, got {mode!r}")
    if rhythmic_archetype not in VALID_RHYTHMIC_ARCH:
        raise ValueError(
            f"rhythmic_archetype must be in {VALID_RHYTHMIC_ARCH}, got {rhythmic_archetype!r}"
        )


def resolve_affect(*, affects_dir: Path, affect_name: str) -> AffectResolution:
    """Load, parse, and validate the affect file for affect_name."""
    affect_data = load_affect_data(affects_dir=affects_dir, affect_name=affect_name)
    affect = _parse_affect(affect_data=affect_data, affect_name=affect_name)
    _validate_affect(affect=affect)
    return affect
