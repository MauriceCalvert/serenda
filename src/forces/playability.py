"""The Forces-conditioned playability seam (#0075, voice_instrument_model.md §5).

Four jobs, all reaching the instrument through the data model (A006, A003):

1. **The vertical veto.** Given a vertical — the pitches sounding at one
   offset, grouped by the *physical instrument* (body) carrying them —
   decide whether that body's actuators can hold it: a keyboard's two
   hands within their span and range, a monophonic instrument's single
   breath. For a consort this is vacuous (one monophonic line per
   instrument); for a keyboard it is the two-hands / hand-span veto that
   chordal texture (Phase 3) must obey. The engine writes one monophonic
   line per voice today, so nothing triggers it yet — it is built here,
   once, as the seam Phase 3c wires through the solve.

2. **The string-reach geometry consumer** (#0075 residual). Given a
   double / multi-stop on a *bowed string* actuator, decide whether the
   bow can physically reach it: every sounding pitch must be stoppable on
   a distinct string within `max_position` and `finger_reach`, the
   chosen strings must be combinable (a `combinable` pair / chain) within
   `max_gap`, and the count must not exceed `max_simultaneous`. This is
   what distinguishes a viol from a violin (playability.md §4.3); it was
   recorded-but-inert before this — the veto treated a `strings` actuator
   by `max_simultaneous` alone.

3. **The per-actuator leap veto** (#0075 residual). The instrument file's
   `actuators[].max_leap` is the *physical* leap ceiling — what the body
   can reach between two consecutive notes. It is distinct from
   `InstrumentProfile.max_leap`, the *stylistic* ceiling resolved from
   the brief / affect (domain.py, playability.md §10). The two come from
   different sources and neither subsumes the other, so BOTH bind: the
   effective ceiling is the stricter (min) of the physical and the
   stylistic — a leap may exceed neither (playability.md §10, this reading
   confirmed against §10's "must not assume the profile value already
   covers it").

4. **The schema validator.** A falsifiable check over an instrument YAML:
   it rejects a missing/malformed range, a monophonic actuator that
   claims polyphony, a `span` method with no span, a non-positive
   per-actuator `max_leap`, a `strings` map with a duplicate key, a
   malformed `max_position` / `finger_reach` / `max_gap`, and a
   `combinable` pair naming an unknown string. The instrument library was
   authored unchecked (playability.md §10); this is the consumer that
   makes the data answerable for itself.

Everything past `range` was inert before this module (playability.md §7);
jobs 2 and 3 retire the last of that inert surface.
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass
from pathlib import Path

import yaml

from common.constants import INSTRUMENTS_DIR

VALID_REACH_METHODS: frozenset[str] = frozenset({"span", "monophonic", "strings"})


@dataclass(frozen=True)
class StringGeometry:
    """The stopping geometry of a bowed/plucked string set (method ==
    "strings"). The single field that most distinguishes a viol from a
    violin (playability.md §4.3): the open-string map, how far the hand
    shifts up a string, the finger-frame offsets a hand position covers,
    which string pairs the bridge lets the bow sound together, and how far
    apart combined strings may sit."""
    strings:      tuple[tuple[str, int], ...]   # (string name, open-string MIDI), ordered low->high
    max_position: int                            # max semitone shift up a string above open
    finger_reach: tuple[int, ...]                # semitone offsets a hand position covers from its base
    combinable:   tuple[frozenset[str], ...]     # string pairs the bow sounds together
    max_gap:      int                            # max string-index gap allowed in a combination

    def _string_index(self) -> dict[str, int]:
        """String name -> its position in the low->high order (for max_gap)."""
        return {name: idx for idx, (name, _open) in enumerate(self.strings)}

    def stoppable_on(self, pitch: int, open_midi: int) -> bool:
        """Can `pitch` be stopped on a string whose open pitch is `open_midi`?
        A stopped pitch is `open + position_shift + finger_offset`, with `0 <=
        position_shift <= max_position` and `finger_offset in finger_reach`
        (playability.md §4.3). An open string (offset 0) is reachable when 0
        is in finger_reach, which every authored set includes."""
        offset: int = pitch - open_midi
        if offset < 0 or offset > self.max_position + max(self.finger_reach):
            return False
        return any(
            0 <= offset - finger <= self.max_position
            for finger in self.finger_reach
        )


@dataclass(frozen=True)
class ActuatorReach:
    """One actuator (a keyboard hand, a wind player's breath, a bow) and
    the constraints on what it can sound at once."""
    name:             str
    lo:               int                  # sounding range low (concert MIDI)
    hi:               int                  # sounding range high
    method:           str                  # one of VALID_REACH_METHODS
    max_simultaneous: int                  # notes this actuator can hold at once
    max_leap:         int                  # PHYSICAL leap ceiling (semitones); see leap_veto
    span:             int | None           # semitones, method == "span"; else None
    geometry:         StringGeometry | None  # method == "strings"; else None
    # The harmonic-series pitch lock of a valveless natural brass (#0106): the
    # only pitches the lip can sound are the partials of the instrument's
    # fundamental. None for every chromatic instrument (the common case); a
    # frozenset of the playable concert-MIDI pitches when the YAML carries
    # `harmonics_fundamental`. See natural_harmonics / harmonic_veto.
    harmonics:        frozenset[int] | None = None

    def can_hold(self, pitches: tuple[int, ...]) -> bool:
        """Can this one actuator sound `pitches` together?"""
        if len(pitches) > self.max_simultaneous:
            return False
        if any(p < self.lo or p > self.hi for p in pitches):
            return False
        if self.harmonics is not None and any(p not in self.harmonics for p in pitches):
            # A natural (valveless) brass can sound only its harmonic series
            # (#0106) — an in-range chromatic pitch off the series is unplayable.
            return False
        if self.method == "span":
            assert self.span is not None, (
                f"actuator {self.name!r}: span method needs a span "
                f"(schema validator should have caught this)"
            )
            if pitches and max(pitches) - min(pitches) > self.span:
                return False
        if self.method == "strings":
            assert self.geometry is not None, (
                f"actuator {self.name!r}: strings method needs geometry "
                f"(schema validator should have caught this)"
            )
            if not multistop_reachable(pitches=pitches, geometry=self.geometry):
                return False
        return True


@dataclass(frozen=True)
class InstrumentReach:
    """One physical instrument's actuators — the reach model the veto and
    the schema validator consume."""
    name:      str
    actuators: tuple[ActuatorReach, ...]


# ---------------------------------------------------------------------------
# String-reach geometry (#0075 residual): is a double / multi-stop reachable?
# ---------------------------------------------------------------------------


def _string_assignments_combinable(
    chosen: tuple[str, ...], geometry: StringGeometry
) -> bool:
    """Is the set of strings `chosen` a legal combination? The bow sounds a
    chord by rolling across a *contiguous run* of strings, so — ordered by
    string index (low->high) — each consecutive chosen pair must be a
    `combinable` pair (the bridge lets the bow cross them) AND sit within
    `max_gap` string indices. The viol's three-string chord (D2 G2 C3) is
    legal because its consecutive pairs (D2,G2) and (G2,C3) are each
    combinable and adjacent, even though the outer D2/C3 pair is neither.
    A single string is trivially combinable."""
    if len(chosen) <= 1:
        return True
    index: dict[str, int] = geometry._string_index()
    combinable_pairs: frozenset[frozenset[str]] = frozenset(geometry.combinable)
    ordered: tuple[str, ...] = tuple(sorted(chosen, key=lambda s: index[s]))
    for a, b in zip(ordered, ordered[1:]):
        if frozenset({a, b}) not in combinable_pairs:
            return False
        if index[b] - index[a] > geometry.max_gap:
            return False
    return True


def multistop_reachable(pitches: tuple[int, ...], geometry: StringGeometry) -> bool:
    """Can the bow physically reach the multi-stop `pitches` together?

    Each sounding pitch must be stoppable on a *distinct* string within the
    instrument's `max_position` / `finger_reach`, and the chosen strings must
    form a legal `combinable` combination within `max_gap` (playability.md
    §4.3). A single pitch (or none) is trivially reachable — one string, one
    finger. Brute-force over the assignment of pitches to distinct strings;
    a multi-stop is at most `max_simultaneous` (2-3) notes over a handful of
    strings, so the search is tiny.

    The `max_simultaneous` cap is owned by `ActuatorReach.can_hold` (it is a
    per-actuator property, not a geometry one); this evaluates the geometry
    reachability of whatever count it is handed."""
    if len(pitches) <= 1:
        return True
    string_items: tuple[tuple[str, int], ...] = geometry.strings
    # For each pitch, the strings it can be stopped on.
    per_pitch_strings: list[list[str]] = [
        [name for name, open_midi in string_items
         if geometry.stoppable_on(pitch=p, open_midi=open_midi)]
        for p in pitches
    ]
    if any(not options for options in per_pitch_strings):
        return False
    for assignment in itertools.product(*per_pitch_strings):
        if len(set(assignment)) != len(assignment):
            continue  # two pitches on one string — the bow cannot sound both
        if _string_assignments_combinable(chosen=assignment, geometry=geometry):
            return True
    return False


# ---------------------------------------------------------------------------
# Per-actuator leap veto (#0075 residual): physical AND stylistic both bind
# ---------------------------------------------------------------------------


def effective_leap_ceiling(physical_max_leap: int, stylistic_max_leap: int) -> int:
    """The leap ceiling a note must not exceed, given the two independent
    sources (playability.md §10): the per-instrument PHYSICAL ceiling
    (`actuators[].max_leap`) and the brief/affect STYLISTIC ceiling
    (`InstrumentProfile.max_leap`). Neither subsumes the other — a leap may
    exceed neither — so the effective ceiling is the stricter (min). This is
    voice-agnostic (D011): it depends on the carrying actuator and the affect,
    not on which voice sounds the leap."""
    assert physical_max_leap > 0, (
        f"physical_max_leap must be a positive semitone count, got "
        f"{physical_max_leap}; fix the instrument file's actuators[].max_leap"
    )
    assert stylistic_max_leap > 0, (
        f"stylistic_max_leap must be a positive semitone count, got "
        f"{stylistic_max_leap}; fix the resolved InstrumentProfile.max_leap"
    )
    return min(physical_max_leap, stylistic_max_leap)


def leap_veto(
    prev_pitch: int,
    pitch: int,
    actuator: ActuatorReach,
    stylistic_max_leap: int,
) -> str | None:
    """Return None if the melodic move `prev_pitch -> pitch` is within the
    effective leap ceiling for `actuator`; else a reason string naming the
    breach. The effective ceiling is `min(actuator.max_leap,
    stylistic_max_leap)` (playability.md §10): the PHYSICAL per-instrument
    ceiling and the STYLISTIC brief/affect ceiling both bind. Voice-agnostic
    (D011); this is the guard side (D010) of the per-actuator leap rule the
    generators prevent."""
    ceiling: int = effective_leap_ceiling(
        physical_max_leap=actuator.max_leap,
        stylistic_max_leap=stylistic_max_leap,
    )
    leap: int = abs(pitch - prev_pitch)
    if leap <= ceiling:
        return None
    which: str = (
        "physical" if actuator.max_leap <= stylistic_max_leap else "stylistic"
    )
    return (
        f"leap {prev_pitch}->{pitch} = {leap} semitones exceeds the effective "
        f"ceiling {ceiling} on actuator {actuator.name!r} (the stricter of "
        f"physical {actuator.max_leap} and stylistic {stylistic_max_leap}; "
        f"{which} binds)"
    )


# ---------------------------------------------------------------------------
# Natural-brass harmonic-series lock (#0106): a valveless trumpet / horn
# sounds ONLY the partials of its fundamental, not a chromatic compass.
# ---------------------------------------------------------------------------


def natural_harmonics(fundamental: int, lo: int, hi: int) -> frozenset[int]:
    """The concert-MIDI pitches a valveless natural brass can sound within
    `[lo, hi]`: the harmonic series of `fundamental`, each partial rounded to
    the nearest equal-tempered semitone (#0106). Partial n sits
    `round(12*log2(n))` semitones above the fundamental, so the set is gapped
    low (wide-spaced partials) and dense high (crowded partials) — the real
    natural-brass behaviour. The longer the tube (the lower the fundamental
    for a given range), the denser the reachable set, which is why a baroque
    horn is nearly chromatic in its top octave where a trumpet is still gapped.

    A pitch rounding to a non-tempered partial (the 7th, 11th, 13th — the
    "out-of-tune" partials the player lipped in practice) lands on its natural
    rounded value; lipping/hand-stopping is a performance refinement past this
    model (it does not enumerate which partials a player would adjust)."""
    assert fundamental > 0, (
        f"natural_harmonics: fundamental must be positive concert MIDI, got "
        f"{fundamental}"
    )
    assert lo <= hi, f"natural_harmonics: empty range [{lo}, {hi}]"
    out: set[int] = set()
    n: int = 1
    while True:
        pitch: int = fundamental + round(12.0 * math.log2(n))
        if pitch > hi:
            break
        if pitch >= lo:
            out.add(pitch)
        n += 1
    return frozenset(out)


def harmonic_veto(pitch: int, actuator: ActuatorReach) -> str | None:
    """Return None if `pitch` is playable on `actuator`'s harmonic series (or
    the actuator has no harmonic lock — every chromatic instrument); else a
    reason naming the breach (#0106). This is the guard side (D010) of the
    natural-brass pitch lock — the per-note analogue of the range fault. A
    brass-scoring generator must PREVENT off-series pitches at source (D008);
    that preventer is wired when such a genre exists (none does today), exactly
    as the reach / leap vetoes wait on the chordal solve."""
    if actuator.harmonics is None:
        return None
    if pitch in actuator.harmonics:
        return None
    return (
        f"pitch {pitch} is not on actuator {actuator.name!r}'s harmonic series "
        f"(a valveless natural brass sounds only its partials, not a chromatic "
        f"compass); nearest playable: "
        f"{min(actuator.harmonics, key=lambda h: abs(h - pitch))}"
    )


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
        ml = act.get("max_leap")
        assert isinstance(ml, int) and ml > 0, (
            f"{where} ({aname}): `max_leap` must be a positive int (semitones), "
            f"got {ml!r}"
        )
        reach = act.get("reach")
        assert isinstance(reach, dict), f"{where} ({aname}): missing `reach` mapping"
        method = reach.get("method")
        assert method in VALID_REACH_METHODS, (
            f"{where} ({aname}): reach.method must be one of "
            f"{sorted(VALID_REACH_METHODS)}, got {method!r}"
        )
        _validate_reach_method(reach=reach, method=method, ms=ms, where=f"{where} ({aname})")
        hf = act.get("harmonics_fundamental")
        if hf is not None:
            assert isinstance(hf, int) and hf > 0, (
                f"{where} ({aname}): `harmonics_fundamental` must be a positive "
                f"int (concert MIDI of the 1st partial), got {hf!r}"
            )
            assert natural_harmonics(fundamental=hf, lo=rng[0], hi=rng[1]), (
                f"{where} ({aname}): `harmonics_fundamental` {hf} yields no "
                f"partials within range {rng} — the instrument could sound "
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
            max_leap=int(a["max_leap"]),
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


def voice_compasses(forces: tuple[str, ...]) -> list[tuple[int, int]]:
    """The absolute (lo, hi) sounding compass of each consort voice, in forces
    order (A006: reach the instrument through its data file).

    Each forces voice rides one monophonic body whose single actuator's
    sounding range is its hard playable compass (#0074). The subject is stated
    in every voice (and as an octave answer), so the seat test (#0098) reads
    every voice's absolute range, not only the narrowest's width."""
    assert forces, "voice_compasses: forces must name at least one instrument"
    compasses: list[tuple[int, int]] = []
    for name in forces:
        reach: InstrumentReach = load_instrument_reach(
            INSTRUMENTS_DIR / f"{name}.yaml"
        )
        assert len(reach.actuators) == 1, (
            f"voice_compasses: a consort voice rides ONE monophonic actuator, "
            f"but {reach.name!r} has {len(reach.actuators)}; forces is for "
            f"single-line instruments"
        )
        actuator: ActuatorReach = reach.actuators[0]
        compasses.append((actuator.lo, actuator.hi))
    return compasses


def tightest_voice_compass(forces: tuple[str, ...]) -> int:
    """The semitone span of the NARROWEST voice in a consort's forces (A006:
    reach the instrument through its data file).

    Each forces voice rides one monophonic body whose single actuator's
    sounding range is its hard playable compass (#0074). The narrowest of
    those compasses is the binding one for a subject every voice must state:
    a subject wider than it cannot be seated in that voice at any octave
    (#0098). Each voice's compass is `hi - lo` in semitones; the subject's
    diatonic-span budget is derived from this by
    `harmony.max_diatonic_span_for_semitones`."""
    return min(hi - lo for lo, hi in voice_compasses(forces=forces))
