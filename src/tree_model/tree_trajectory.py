"""Bind authored metric attacks and directed approaches to chord or scale domains."""
from typing import Iterator, Mapping

from .loader import mapping
from .tree_demands import BoundDevice, Demand, DeviceContext
from .tree_frame import Frame
from .tree_tonality import OCTAVE, covering, scale_pitches
from .tree_values import exact, require


MOTIONS = {
    "step_up": (1, 2),
    "step_down": (-2, -1),
    "step": (-2, -1, 1, 2),
    "up": (1, 7),
    "down": (-7, -1),
    "move": (-7, -1, 1, 7),
    "any": (-12, 12),
}


def admits_motion(motion: tuple[int, ...], delta: int) -> bool:
    return any(low <= delta <= high for low, high in zip(motion[::2], motion[1::2], strict=True))


def trajectory(context: DeviceContext, frame: Frame, args: Mapping) -> Iterator[BoundDevice]:
    part, = context.parts(frame, (args["role"],))
    rules = args["rules"]
    require(rules["kind"] == "trajectory_rules", frame.address, "trajectory needs trajectory_rules")
    profile = args["profile"]
    require(profile in rules["profiles"], frame.address, f"unknown trajectory profile {profile}")
    band = context.band(part, rules["register"])
    at = frame.start
    demands = []
    for event in rules["profiles"][profile]:
        duration = exact(event["duration"])
        slots = covering(args["harmony"], at, at + duration)
        if not slots:
            return
        degrees = event.get("degrees", ())
        pcs = tuple(slots[0].key.pitch(degree) % OCTAVE for degree in degrees)
        candidates = tuple(pitch for _, pitch in scale_pitches(slots[0].key, band)
                           if (not pcs or pitch % OCTAVE in pcs)
                           and (event["field"] == "scale" or all(pitch % OCTAVE in slot.chord() for slot in slots)))
        motion = MOTIONS[event["motion"]]
        demands.append(Demand(at, duration, part, frame.address, candidates, voiced_chord=event["field"] == "chord",
                              incoming=motion))
        at += duration
    if at == frame.end:
        rows = tuple(demands)
        yield BoundDevice({"attacks": rows}, rows)


def validate_trajectory(rules: dict, where: str, limit: int) -> None:
    from .tree_rule_validation import register
    register(rules["register"], where)
    profiles = rules["profiles"]
    require(isinstance(profiles, Mapping) and 0 < len(profiles) <= limit, where, "invalid profile palette")
    for name, events in profiles.items():
        require(isinstance(events, (tuple, list)) and 0 < len(events) <= limit, where, f"invalid events for {name}")
        for event in events:
            fields = "duration field motion degrees" if "degrees" in event else "duration field motion"
            mapping(event, fields, where)
            require(exact(event["duration"]) > 0 and event["field"] in ("chord", "scale")
                    and event["motion"] in MOTIONS, where, f"invalid attack in {name}")
            degrees = event.get("degrees", ())
            require(isinstance(degrees, (tuple, list)) and all(type(degree) is int and 1 <= degree <= 7
                        for degree in degrees), where, f"invalid anchor degrees in {name}")


def contour_cost(group: tuple[Demand, ...], pitches: tuple[int, ...], previous: Mapping) -> int:
    return sum(len(row.pitches) for row, pitch in zip(group, pitches, strict=True)
               if row.preferred_motion and row.part in previous
               and not admits_motion(row.preferred_motion, pitch - previous[row.part][0]))
