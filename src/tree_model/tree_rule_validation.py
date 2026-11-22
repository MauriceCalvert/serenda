"""Validate nested role and cadence rule records before search."""
from collections.abc import Mapping

from .loader import mapping, named, weighted
from .tree_tonality import MIDI_MAX, Slot, area, Key
from .tree_values import exact, require

_TEST_KEY = Key(0, "major")


def chord_goal(value: object, where: str) -> None:
    require(isinstance(value, str) and value, where, "expected a Roman numeral")
    Slot(exact(0), exact(1), _TEST_KEY, value).chord()


def key_area(value: object, where: str) -> None:
    if value == "home":
        return
    mapping(value, "steps mode", where)
    area(_TEST_KEY, value)


def register(value: object, where: str) -> None:
    require(isinstance(value, (tuple, list)) and len(value) == 2
            and all(type(pitch) is int for pitch in value)
            and 0 <= value[0] <= value[1] <= MIDI_MAX, where, "invalid MIDI register")


def role_rules(data: dict, where: str, limit: int) -> None:
    registers = data["registers"]
    require(isinstance(registers, Mapping) and registers, where, "missing role registers")
    for role, band in registers.items():
        named(role, where)
        register(band, where)
    require(tuple(data["anchor_kinds"]) == ("harmonic_slot_start",), where, "unknown handoff anchor kind")
    weights = data["weights"]
    require(isinstance(weights, Mapping) and set(weights) <= {"leap_semitones"}
            and all(type(cost) is int and cost >= 0 for cost in weights.values()), where, "unknown or negative cost")
    relations = data["relations"]
    if isinstance(relations, Mapping) and "strikes" in relations:
        mapping(relations, "bass_members strikes", where)
        members = tuple(relations["bass_members"])
        require(members and len(members) == len(set(members))
                and all(type(degree) is int and 1 <= degree <= 3 for degree in members),
                where, "invalid bass chord members")
        for rhythm, _ in weighted(relations["strikes"], where, limit):
            strike_rule(rhythm, set(registers), where)
        return
    mapping(relations, "bass_degree maximize_shared_tone", where)
    require(relations["bass_degree"] in ("chord_root", "any_chord_member")
            and type(relations["maximize_shared_tone"]) is bool, where, "invalid role relations")


def strike_rule(rhythm: object, roles: set[str], where: str) -> None:
    require(isinstance(rhythm, (tuple, list)) and rhythm, where, "missing strike schedule")
    for strike in rhythm:
        require(isinstance(strike, Mapping), where, "strike needs a mapping")
        fields = "at voices" + (" move" if "move" in strike else "") + (" grips" if "grips" in strike else "")
        mapping(strike, fields, where)
        require(bool(strike["voices"]) and set(strike["voices"]) <= roles, where, "strike names unknown roles")
        require(type(strike.get("move", False)) is bool, where, "strike move must be boolean")
        grips = strike.get("grips", {})
        require(isinstance(grips, Mapping) and set(grips) <= set(strike["voices"])
                and all(type(size) is int and 2 <= size <= 3 for size in grips.values()),
                where, "grip cardinality must be two or three for an attacking role")
    offsets = tuple(exact(strike["at"]) for strike in rhythm)
    require(offsets[0] == 0 and tuple(sorted(set(offsets))) == offsets
            and set(rhythm[0]["voices"]) == roles,
            where, "strike schedule must start all roles together with increasing offsets")


def cadence_rules(data: dict, where: str, limit: int) -> None:
    require(data["kind_name"] == "authentic", where, "unsupported cadence kind")
    for numeral in data.get("preparation", ()):
        chord_goal(numeral, where)
    arrival = data["arrival"]
    mapping(arrival, "chord bass upper", where)
    chord_goal(arrival["chord"], where)
    for name in ("bass", "upper"):
        motion = arrival[name]
        mapping(motion, "role from to", where)
        named(motion["role"], where)
        require(all(type(motion[key]) is int and 1 <= motion[key] <= 7 for key in ("from", "to")),
                where, "cadence needs scale degrees")
    require(arrival["bass"]["role"] != arrival["upper"]["role"], where, "cadence roles must differ")
    for recipe, _ in weighted(data["lead_in"], where, limit):
        require(isinstance(recipe, (tuple, list)) and len(recipe) >= 2, where, "cadence needs preparation and arrival")
        for chord in recipe:
            mapping(chord, "chord duration", where)
            chord_goal(chord["chord"], where)
            require(exact(chord["duration"]) > 0, where, "cadence duration must be positive")
        require(recipe[-1]["chord"] == arrival["chord"], where, "recipe must end on its declared arrival")
