"""The per-field rules of the instrument schema (playability.md section 9): which keys each level of
an instrument file may carry, and the value checks for its optional fields.

Split from ``playability_schema_loader`` (M008 size), which keeps the file's structure, the reach
geometry and the loading. Each allowlist below is exactly the set of keys a reader reads (#0380,
operator ruling 2026-09-15): an undeclared key -- a misspelling, or a field nothing reads -- is
refused at load, naming the file, the key and the legal set, never silently ignored (L021).
"""
from __future__ import annotations

import re

from common.constants import MIDI_DATA_MAX
from common.domain_instrument import assert_tessitura_in_compass
from playability.playability_reach_model import VALID_REACH_METHODS

# Top level, every key REQUIRED: `name` (= the file stem) and `actuators` (this validator and
# load_instrument_reach), `gm_program` (driver_capability.part_instrument, the rendered audition's
# General MIDI program) and `label` (annotation.formation_line: the instrument's words in Bob's
# FORMATION line, nvoice_parts.md S8.3).
TOP_LEVEL_KEYS: frozenset[str] = frozenset({"name", "label", "gm_program", "actuators"})
# One actuator: identity and limits (this validator and the reach loader), the planning band
# (driver_scoring -> Instrument), and the capability port (driver_capability: simultaneity, breath,
# the natural-brass lock).
ACTUATOR_KEYS: frozenset[str] = frozenset({
    "name", "range", "max_simultaneous", "reach", "tessitura_low", "tessitura_high",
    "requires_rest", "breath_unit", "harmonics_fundamental", "appoggiatura_min_attack_ms", "turn_min_attack_ms",
})
# The reach block, per method: the keys `_validate_reach_method` and `_geometry_from_reach` read.
REACH_KEYS: dict[str, frozenset[str]] = {
    "span": frozenset({"method", "span"}),
    "monophonic": frozenset({"method"}),
    "strings": frozenset({"method", "strings", "max_position", "finger_reach", "max_gap", "combinable"}),
}
assert set(REACH_KEYS) == set(VALID_REACH_METHODS), (
    f"REACH_KEYS declares methods {sorted(REACH_KEYS)} but the reach methods are "
    f"{sorted(VALID_REACH_METHODS)}; every reach method needs its key allowlist"
)

# A breath_unit is a positive whole-note span written as a fraction string
# ('2', '3/2') -- the .brief Fraction-as-string convention (src/brief/brief_dump),
# kept here so the instrument YAML and the serialized brief agree on one form.
_BREATH_UNIT_RE: re.Pattern[str] = re.compile(r"^\d+(?:/\d+)?$")


def assert_declared_keys(*, mapping: dict, legal: frozenset[str], where: str) -> None:
    """Refuse a key `legal` does not declare (#0380): a misspelling, or a field no reader reads."""
    undeclared: list[str] = sorted(str(k) for k in set(mapping) - legal)
    assert not undeclared, (
        f"{where}: undeclared key(s) {undeclared} -- a misspelling, or a field nothing reads. "
        f"The keys it may carry: {sorted(legal)}; fix the instrument YAML"
    )


def validate_gm_program(*, data: dict, source: str) -> None:
    """The REQUIRED General MIDI program: an int in [0, MIDI_DATA_MAX], the 0-based program_change
    value the part's Instrument carries into the .mid. Absent is refused, never silently the
    harpsichord's (L021; nvoice_parts.md S9.3). A YAML `true` is an int to Python, so a bool is refused
    explicitly."""
    gm: object = data.get("gm_program")
    assert isinstance(gm, int) and not isinstance(gm, bool) and 0 <= gm <= MIDI_DATA_MAX, (
        f"{source}: `gm_program` must be an int General MIDI program in [0, {MIDI_DATA_MAX}] "
        f"(0-based program_change), got {gm!r}; add or fix it in the instrument YAML"
    )


def validate_ornament_timing(*, act: dict, where: str) -> None:
    """Validate declared ornament attack-spacing floors."""
    for key in ("appoggiatura_min_attack_ms", "turn_min_attack_ms"):
        if key in act:
            value = act[key]
            assert type(value) is int and value > 0, (
                f"{where}: {key} must be a positive integer in milliseconds, got {value!r}"
            )


def validate_tessitura(*, act: dict, rng: list[int], where: str) -> None:
    """The optional planning band: int MIDI bounds inside the actuator's validated `range`, checked at
    load against the same rule `Instrument` asserts when a piece composes."""
    for key in ("tessitura_low", "tessitura_high"):
        value: object = act.get(key)
        assert value is None or (isinstance(value, int) and not isinstance(value, bool)), (
            f"{where}: `{key}` must be an int MIDI pitch, got {value!r}; fix the instrument YAML"
        )
    assert_tessitura_in_compass(
        name=where, sounding_low=rng[0], sounding_high=rng[1],
        tessitura_low=act.get("tessitura_low"), tessitura_high=act.get("tessitura_high"),
    )


def _valid_breath_unit(value: object) -> bool:
    """True iff `value` is a positive breath span in the fraction-string form.
    Pure string arithmetic (never Fraction()), so a malformed value is rejected
    with a clear message instead of raising deep in a parse."""
    if not isinstance(value, str) or not _BREATH_UNIT_RE.match(value):
        return False
    num_str, _, den_str = value.partition("/")
    den: int = int(den_str) if den_str else 1
    return den > 0 and int(num_str) > 0


def validate_breath(*, act: dict, where: str) -> None:
    """A breathing actuator (`requires_rest`) needs a positive fraction-string
    `breath_unit`; a non-breathing body must not carry one (playability.md S9)."""
    rr = act.get("requires_rest", False)
    assert isinstance(rr, bool), (
        f"{where}: `requires_rest` must be a bool, got {rr!r}"
    )
    bu = act.get("breath_unit")
    if rr:
        assert _valid_breath_unit(bu), (
            f"{where}: a breathing actuator (requires_rest) needs a positive "
            f"`breath_unit` as a fraction string ('2', '3/2'), got {bu!r}"
        )
        return
    assert bu is None, (
        f"{where}: `breath_unit` {bu!r} set without requires_rest; breath_unit "
        f"belongs only to a breathing body"
    )
