"""Schema validation and loading (playability.md section 9): the falsifiable
check over an instrument YAML and the loader that builds it into the reach
model. The instrument library was authored unchecked (playability.md
section 10); this is the consumer that makes the data answerable for itself.

The key set is closed at every level (#0380): the allowlists and the optional-field
value checks live in ``playability_schema_fields``. ``load_instrument_data`` is the one
way an instrument YAML is read, so every consumer sees a validated file.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from playability.playability_natural_brass import natural_harmonics
from playability.playability_reach_model import (
    VALID_REACH_METHODS,
    ActuatorReach,
    InstrumentReach,
)
from playability.playability_schema_fields import (
    ACTUATOR_KEYS,
    REACH_KEYS,
    TOP_LEVEL_KEYS,
    assert_declared_keys,
    validate_breath,
    validate_gm_program,
    validate_ornament_timing,
    validate_tessitura,
)
from playability.playability_string_geometry import StringGeometry


def validate_instrument_data(data: object, source: str) -> None:
    """Reject a malformed instrument file (playability.md section 9 schema). Raises
    AssertionError naming the offending field; the message makes the fix
    obvious. `source` is the file path or label for the message. An undeclared key
    at any level is refused, never ignored (#0380)."""
    assert isinstance(data, dict), f"{source}: instrument file must be a mapping"
    assert_declared_keys(mapping=data, legal=TOP_LEVEL_KEYS, where=source)
    assert isinstance(data.get("name"), str) and data["name"], (
        f"{source}: missing top-level string `name`"
    )
    assert isinstance(data.get("label"), str) and data["label"].strip(), (
        f"{source}: missing top-level string `label` -- the instrument's words in Bob's FORMATION line "
        f"(\"alto recorder\"); a fallback to the stem is forbidden (L021)"
    )
    validate_gm_program(data=data, source=source)
    actuators = data.get("actuators")
    assert isinstance(actuators, list) and len(actuators) >= 1, (
        f"{source}: `actuators` must be a non-empty list"
    )
    seen_names: set[str] = set()
    for idx, act in enumerate(actuators):
        _validate_actuator(act=act, where=f"{source}: actuator {idx}", seen_names=seen_names)


def _validate_actuator(*, act: object, where: str, seen_names: set[str]) -> None:
    """One actuator: its closed key set, identity, compass, planning band, breath, reach
    and natural-brass lock. Records its name in `seen_names` (a duplicate refuses)."""
    assert isinstance(act, dict), f"{where} must be a mapping"
    assert_declared_keys(mapping=act, legal=ACTUATOR_KEYS, where=where)
    aname = act.get("name")
    assert isinstance(aname, str) and aname, f"{where}: missing string `name`"
    assert aname not in seen_names, (
        f"{where}: duplicate actuator name {aname!r}"
    )
    seen_names.add(aname)
    named: str = f"{where} ({aname})"
    rng = act.get("range")
    assert (
        isinstance(rng, list) and len(rng) == 2
        and all(isinstance(x, int) for x in rng) and rng[0] < rng[1]
    ), f"{named}: `range` must be [low, high] ints with low < high, got {rng!r}"
    ms = act.get("max_simultaneous")
    assert isinstance(ms, int) and ms >= 1, (
        f"{named}: `max_simultaneous` must be an int >= 1, got {ms!r}"
    )
    validate_tessitura(act=act, rng=rng, where=named)
    validate_breath(act=act, where=named)
    validate_ornament_timing(act=act, where=named)
    reach = act.get("reach")
    assert isinstance(reach, dict), f"{named}: missing `reach` mapping"
    method = reach.get("method")
    assert method in VALID_REACH_METHODS, (
        f"{named}: reach.method must be one of "
        f"{sorted(VALID_REACH_METHODS)}, got {method!r}"
    )
    assert_declared_keys(mapping=reach, legal=REACH_KEYS[method], where=f"{named} reach ({method})")
    _validate_reach_method(reach=reach, method=method, ms=ms, where=named)
    hf = act.get("harmonics_fundamental")
    if hf is None:
        return
    assert isinstance(hf, int) and hf > 0, (
        f"{named}: `harmonics_fundamental` must be a positive "
        f"int (concert MIDI of the 1st partial), got {hf!r}"
    )
    assert natural_harmonics(fundamental=hf, lo=rng[0], hi=rng[1]), (
        f"{named}: `harmonics_fundamental` {hf} yields no "
        f"partials within range {rng} \u2014 the instrument could sound "
        f"nothing; fix the fundamental or the range"
    )


def _validate_reach_method(reach: dict, method: str, ms: int, where: str) -> None:
    if method == "span":
        span = reach.get("span")
        assert isinstance(span, int) and span > 0, (
            f"{where}: span method needs a positive int `span`, got {span!r}"
        )
        return
    if method == "monophonic":
        assert ms == 1, (
            f"{where}: a monophonic actuator sounds one note at a time, so "
            f"max_simultaneous must be 1, got {ms}"
        )
        return
    # method == "strings": validate the open-string map, the stopping
    # geometry, and the combinable pairs (#0075: the geometry consumer reads
    # all of these, so the validator must answer for their shape).
    strings = reach.get("strings")
    assert isinstance(strings, dict) and len(strings) >= 1, (
        f"{where}: strings method needs a non-empty `strings` open-string map"
    )
    assert all(isinstance(v, int) for v in strings.values()), (
        f"{where}: every `strings` value must be an int MIDI pitch, got {strings!r}"
    )
    max_position = reach.get("max_position")
    assert isinstance(max_position, int) and max_position >= 0, (
        f"{where}: strings method needs a non-negative int `max_position` "
        f"(semitone shift up a string), got {max_position!r}"
    )
    finger_reach = reach.get("finger_reach")
    assert (
        isinstance(finger_reach, list) and len(finger_reach) >= 1
        and all(isinstance(x, int) and x >= 0 for x in finger_reach)
        and 0 in finger_reach
    ), (
        f"{where}: `finger_reach` must be a non-empty list of non-negative int "
        f"offsets including 0 (the open / base finger), got {finger_reach!r}"
    )
    max_gap = reach.get("max_gap")
    assert isinstance(max_gap, int) and max_gap >= 1, (
        f"{where}: `max_gap` must be an int >= 1 (string-index gap), got {max_gap!r}"
    )
    combinable = reach.get("combinable", [])
    assert isinstance(combinable, list), f"{where}: `combinable` must be a list of pairs"
    for pair in combinable:
        assert (
            isinstance(pair, list) and len(pair) == 2
            and all(s in strings for s in pair) and pair[0] != pair[1]
        ), (
            f"{where}: combinable pair {pair!r} must name two distinct strings "
            f"present in the open-string map {sorted(strings)}"
        )


def _geometry_from_reach(reach: dict) -> StringGeometry:
    """Build the string-stopping geometry from a validated `strings` reach
    block. Strings are ordered low->high by open-string pitch so string-index
    gaps (`max_gap`) read in the physical low-to-high order."""
    ordered: tuple[tuple[str, int], ...] = tuple(
        sorted(
            ((name, int(midi)) for name, midi in reach["strings"].items()),
            key=lambda item: item[1],
        )
    )
    return StringGeometry(
        strings=ordered,
        max_position=int(reach["max_position"]),
        finger_reach=tuple(int(x) for x in reach["finger_reach"]),
        combinable=tuple(frozenset(pair) for pair in reach.get("combinable", [])),
        max_gap=int(reach["max_gap"]),
    )


def load_instrument_data(path: Path) -> dict:
    """Read one instrument file and validate it against the closed schema (#0380). The one way
    an instrument YAML is read -- the reach model, driver_scoring's `Instrument` build, the
    consort keyboard test and the exordium ceiling all come through here, so none of them can
    read a misspelt or out-of-range field silently."""
    assert path.exists(), f"instrument file not found: {path}"
    with path.open(encoding="utf-8") as fh:
        data: object = yaml.safe_load(fh)
    validate_instrument_data(data=data, source=str(path))
    assert isinstance(data, dict)  # validated above; for the type checker
    assert data["name"] == path.stem, (
        f"{path}: `name: {data['name']}` must be the file stem {path.stem!r}; fix the instrument YAML"
    )
    return data


def load_instrument_reach(path: Path) -> InstrumentReach:
    """Load and validate one instrument file into its reach model."""
    data: dict = load_instrument_data(path)
    actuators: tuple[ActuatorReach, ...] = tuple(
        ActuatorReach(
            name=a["name"],
            lo=int(a["range"][0]),
            hi=int(a["range"][1]),
            method=a["reach"]["method"],
            max_simultaneous=int(a["max_simultaneous"]),
            span=int(a["reach"]["span"]) if a["reach"]["method"] == "span" else None,
            geometry=(
                _geometry_from_reach(reach=a["reach"])
                if a["reach"]["method"] == "strings" else None
            ),
            harmonics=(
                natural_harmonics(
                    fundamental=int(a["harmonics_fundamental"]),
                    lo=int(a["range"][0]),
                    hi=int(a["range"][1]),
                )
                if a.get("harmonics_fundamental") is not None else None
            ),
        )
        for a in data["actuators"]
    )
    return InstrumentReach(name=data["name"], actuators=actuators)
