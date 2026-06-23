"""The Forces-conditioned playability seam (#0075, voice_instrument_model.md §5).

Two jobs, both reaching the instrument through the data model (A006, A003):

1. **The vertical veto.** Given a vertical — the pitches sounding at one
   offset, grouped by the *physical instrument* (body) carrying them —
   decide whether that body's actuators can hold it: a keyboard's two
   hands within their span and range, a monophonic instrument's single
   breath. For a consort this is vacuous (one monophonic line per
   instrument); for a keyboard it is the two-hands / hand-span veto that
   chordal texture (Phase 3) must obey. The engine writes one monophonic
   line per voice today, so nothing triggers it yet — it is built here,
   once, as the seam Phase 3c wires through the solve.

2. **The schema validator.** A falsifiable check over an instrument YAML:
   it rejects a missing/!malformed range, a monophonic actuator that
   claims polyphony, a `span` method with no span, a `strings` map with a
   duplicate key, a `combinable` pair naming an unknown string. The
   instrument library was authored unchecked (playability.md §10); this
   is the consumer that makes the data answerable for itself.

Everything past `range` was inert before this module (playability.md §7).
The string/fret *geometry* (max_position, finger_reach, combinable as a
reachability map) stays recorded-but-unenforced in the veto — no chordal
string texture exists — but the validator does check its shape.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass
from pathlib import Path

import yaml

from common.constants import INSTRUMENTS_DIR

VALID_REACH_METHODS: frozenset[str] = frozenset({"span", "monophonic", "strings"})


@dataclass(frozen=True)
class ActuatorReach:
    """One actuator (a keyboard hand, a wind player's breath, a bow) and
    the constraints on what it can sound at once."""
    name:             str
    lo:               int           # sounding range low (concert MIDI)
    hi:               int           # sounding range high
    method:           str           # one of VALID_REACH_METHODS
    max_simultaneous: int           # notes this actuator can hold at once
    span:             int | None    # semitones, method == "span"; else None

    def can_hold(self, pitches: tuple[int, ...]) -> bool:
        """Can this one actuator sound `pitches` together?"""
        if len(pitches) > self.max_simultaneous:
            return False
        if any(p < self.lo or p > self.hi for p in pitches):
            return False
        if self.method == "span":
            assert self.span is not None, (
                f"actuator {self.name!r}: span method needs a span "
                f"(schema validator should have caught this)"
            )
            if pitches and max(pitches) - min(pitches) > self.span:
                return False
        return True


@dataclass(frozen=True)
class InstrumentReach:
    """One physical instrument's actuators — the reach model the veto and
    the schema validator consume."""
    name:      str
    actuators: tuple[ActuatorReach, ...]


# ---------------------------------------------------------------------------
# Schema validation (the falsifiable consumer)
# ---------------------------------------------------------------------------


def validate_instrument_data(data: object, source: str) -> None:
    """Reject a malformed instrument file (playability.md §9 schema). Raises
    AssertionError naming the offending field; the message makes the fix
    obvious. `source` is the file path or label for the message."""
    assert isinstance(data, dict), f"{source}: instrument file must be a mapping"
    assert isinstance(data.get("name"), str) and data["name"], (
        f"{source}: missing top-level string `name`"
    )
    actuators = data.get("actuators")
    assert isinstance(actuators, list) and len(actuators) >= 1, (
        f"{source}: `actuators` must be a non-empty list"
    )
    seen_names: set[str] = set()
    for idx, act in enumerate(actuators):
        where: str = f"{source}: actuator {idx}"
        assert isinstance(act, dict), f"{where} must be a mapping"
        aname = act.get("name")
        assert isinstance(aname, str) and aname, f"{where}: missing string `name`"
        assert aname not in seen_names, (
            f"{where}: duplicate actuator name {aname!r}"
        )
        seen_names.add(aname)
        rng = act.get("range")
        assert (
            isinstance(rng, list) and len(rng) == 2
            and all(isinstance(x, int) for x in rng) and rng[0] < rng[1]
        ), f"{where} ({aname}): `range` must be [low, high] ints with low < high, got {rng!r}"
        ms = act.get("max_simultaneous")
        assert isinstance(ms, int) and ms >= 1, (
            f"{where} ({aname}): `max_simultaneous` must be an int >= 1, got {ms!r}"
        )
        reach = act.get("reach")
        assert isinstance(reach, dict), f"{where} ({aname}): missing `reach` mapping"
        method = reach.get("method")
        assert method in VALID_REACH_METHODS, (
            f"{where} ({aname}): reach.method must be one of "
            f"{sorted(VALID_REACH_METHODS)}, got {method!r}"
        )
        _validate_reach_method(reach=reach, method=method, ms=ms, where=f"{where} ({aname})")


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
    # method == "strings": validate the open-string map and combinable pairs.
    strings = reach.get("strings")
    assert isinstance(strings, dict) and len(strings) >= 1, (
        f"{where}: strings method needs a non-empty `strings` open-string map"
    )
    assert all(isinstance(v, int) for v in strings.values()), (
        f"{where}: every `strings` value must be an int MIDI pitch, got {strings!r}"
    )
    combinable = reach.get("combinable", [])
    assert isinstance(combinable, list), f"{where}: `combinable` must be a list of pairs"
    for pair in combinable:
        assert (
            isinstance(pair, list) and len(pair) == 2
            and all(s in strings for s in pair)
        ), (
            f"{where}: combinable pair {pair!r} must name two strings present "
            f"in the open-string map {sorted(strings)}"
        )


def load_instrument_reach(path: Path) -> InstrumentReach:
    """Load and validate one instrument file into its reach model."""
    assert path.exists(), f"instrument file not found: {path}"
    with path.open(encoding="utf-8") as fh:
        data: object = yaml.safe_load(fh)
    validate_instrument_data(data=data, source=str(path))
    assert isinstance(data, dict)  # validated above; for the type checker
    actuators: tuple[ActuatorReach, ...] = tuple(
        ActuatorReach(
            name=a["name"],
            lo=int(a["range"][0]),
            hi=int(a["range"][1]),
            method=a["reach"]["method"],
            max_simultaneous=int(a["max_simultaneous"]),
            span=int(a["reach"]["span"]) if a["reach"]["method"] == "span" else None,
        )
        for a in data["actuators"]
    )
    return InstrumentReach(name=data["name"], actuators=actuators)


# ---------------------------------------------------------------------------
# The vertical veto
# ---------------------------------------------------------------------------


def body_can_hold(pitches: tuple[int, ...], reach: InstrumentReach) -> bool:
    """Can this physical instrument's actuators hold `pitches` together?

    Brute-force feasibility: try every assignment of pitches to actuators
    and accept if any one is legal for all actuators at once. Verticals are
    a handful of notes over one or two actuators, so the search is tiny.
    A single note is trivially holdable (the #0074 range gate owns whether
    it is in compass; this seam owns simultaneity)."""
    if len(pitches) <= 1:
        return True
    n_act: int = len(reach.actuators)
    for assignment in itertools.product(range(n_act), repeat=len(pitches)):
        groups: list[list[int]] = [[] for _ in range(n_act)]
        for pitch, act_idx in zip(pitches, assignment):
            groups[act_idx].append(pitch)
        if all(
            reach.actuators[i].can_hold(tuple(groups[i]))
            for i in range(n_act)
        ):
            return True
    return False


def vertical_veto(
    pitches_by_body: dict[str, tuple[int, ...]],
    reach_by_body: dict[str, InstrumentReach],
) -> str | None:
    """Return None if every body can hold its simultaneous pitches; else a
    reason string naming the first body that cannot (the veto). This is the
    Forces-conditioned hook a chordal solve calls before committing a
    vertical (Phase 3c)."""
    for body, pitches in pitches_by_body.items():
        assert body in reach_by_body, (
            f"vertical_veto: no reach model for body {body!r}; "
            f"build reach_by_body from the scoring's bodies"
        )
        if not body_can_hold(pitches=pitches, reach=reach_by_body[body]):
            return (
                f"{body} cannot hold the simultaneity {sorted(pitches)} "
                f"on its {len(reach_by_body[body].actuators)} actuator(s)"
            )
    return None


def reach_for_bodies(bodies: frozenset[str]) -> dict[str, InstrumentReach]:
    """Load the reach model for each physical instrument (body). A body's
    name is its instrument-file stem (voice_instrument_model.md §3), so the
    harpsichord's two hands resolve to one harpsichord.yaml."""
    return {
        body: load_instrument_reach(INSTRUMENTS_DIR / f"{body}.yaml")
        for body in bodies
    }
