"""Compile chordal articulation independently of the harmonic rhythm."""
from fractions import Fraction
from typing import Iterator, Mapping

from .loader import mapping, weighted
from .tree_demands import Demand, DeviceContext
from .tree_frame import Frame
from .tree_tonality import Slot, pitches
from .tree_values import exact, ranked, require


def articulated(context: DeviceContext, frame: Frame, slot: Slot,
                roles: tuple[str, ...], parts: tuple[int, ...], rule: Mapping) -> Iterator[tuple[Demand, ...]]:
    start, end = max(slot.start, frame.start), min(slot.end, frame.end)
    patterns = weighted(rule["relations"]["strikes"], frame.address, context.budget.limits["max_domain"])
    options = tuple((pattern, weight) for pattern, weight in patterns if fits(pattern, end - start, roles, frame.address))
    require(options, frame.address, f"no attack pattern fits slot at {start}", "infeasible")
    for pattern in ranked(context.seed, frame.address, f"strikes/{start}", list(options)):
        yield materialize(context, frame, slot, roles, parts, rule, pattern, start, end)


def materialize(context: DeviceContext, frame: Frame, slot: Slot, roles: tuple[str, ...],
                parts: tuple[int, ...], rule: Mapping, pattern: tuple, start: Fraction,
                end: Fraction) -> tuple[Demand, ...]:
    rows = []
    for role, part in zip(roles, parts, strict=True):
        events = [(start + exact(strike["at"]), strike.get("move", False))
                  for strike in pattern if role in strike["voices"]]
        band = context.band(part, rule["registers"][role])
        members = slot.chord()
        choices = rule["relations"]["bass_members"] if role == "bass" else range(1, len(members) + 1)
        domain = tuple(sorted({pitch for index in choices for pitch in pitches(members[index - 1], band)}))
        stops = [onset for onset, _ in events[1:]] + [end]
        for (onset, move), stop in zip(events, stops, strict=True):
            rows.append(Demand(onset, stop - onset, part, frame.address, domain,
                               rule["weights"]["leap_semitones"], must_move=move, voiced_chord=True))
    return tuple(rows)


def fits(pattern: tuple, span: Fraction, roles: tuple[str, ...], address: str) -> bool:
    for strike in pattern:
        fields = "at voices move" if "move" in strike else "at voices"
        mapping(strike, fields, address)
        require(set(strike["voices"]) <= set(roles) and strike["voices"], address, "invalid strike voices")
        require(type(strike.get("move", False)) is bool, address, "move must be boolean")
    offsets = tuple(exact(strike["at"]) for strike in pattern)
    require(offsets and offsets[0] == 0 and tuple(sorted(set(offsets))) == offsets
            and set(pattern[0]["voices"]) == set(roles), address, "strikes must start together and increase")
    return offsets[-1] < span
