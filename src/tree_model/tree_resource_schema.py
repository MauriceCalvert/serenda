"""Validate the finite domains in each authored resource kind."""
from .loader import mapping, positive, weighted
from .tree_rule_validation import cadence_rules, chord_goal, key_area, role_rules
from .tree_values import exact, require
from .tree_trajectory import MOTIONS, validate_trajectory

def validate_resource(resource: dict, where: str, limit: int) -> None:
    validators = {"motif_rules": motif, "harmonic_rules": harmonic, "cadence_rules": cadence, "role_rules": role_rules,
                  "trajectory_rules": validate_trajectory}
    validate = validators.get(resource["kind"])
    if validate is not None:
        validate(resource, where, limit)


def motif(resource: dict, where: str, limit: int) -> None:
    if "net_degrees" in resource:
        band = resource["net_degrees"]
        require(isinstance(band, (list, tuple)) and len(band) == 2
                and all(type(step) is int for step in band) and band[0] <= band[1],
                where, "net_degrees needs ordered integer endpoints")
    mapping(resource["accents"], "required_phase require_chord_tone", where)
    phases = {exact(value) for value in resource["accents"]["required_phase"]}
    lengths = {exact(value) for value, _ in weighted(resource["lengths"], where, limit)}
    require(type(resource["accents"]["require_chord_tone"]) is bool, where, "invalid accent flag")
    for degree, _ in weighted(resource["first_degrees"], where, limit):
        positive(degree, where)
    for step, _ in weighted(resource["steps"], where, limit):
        require(type(step) is int, where, "motif steps must be integers")
    for rhythm, _ in weighted(resource["rhythms"], where, limit):
        at = exact(0)
        onsets = set()
        for item in rhythm:
            duration = exact(item)
            require(duration > 0, where, "rhythm has a nonpositive duration")
            onsets.add(at)
            at += duration
        require(at in lengths and phases <= onsets, where, "rhythm violates length or accent policy")


def harmonic(resource: dict, where: str, limit: int) -> None:
    require(resource["entrances"] and resource["exits"], where, "missing chord goals")
    for numeral in (*resource["entrances"], *resource["exits"]):
        chord_goal(numeral, where)
    for numeral, rows in resource["transitions"].items():
        chord_goal(numeral, where)
        for target, _ in weighted(rows, where, limit):
            chord_goal(target, where)
    for edge in resource["key_edges"]:
        mapping(edge, "from to weight", where)
        key_area(edge["from"], where)
        key_area(edge["to"], where)
        positive(edge["weight"], where)
    for pivot in resource["pivots"]:
        mapping(pivot, "from to exit entry", where)
        key_area(pivot["from"], where)
        key_area(pivot["to"], where)
        chord_goal(pivot["exit"], where)
        chord_goal(pivot["entry"], where)
    require(all(exact(value) > 0 for value, _ in weighted(resource["slot_lengths"], where, limit)),
            where, "slot lengths must be positive")


def cadence(resource: dict, where: str, limit: int) -> None:
    cadence_rules(resource, where, limit)
    if "approach" in resource:
        validate_approach(resource, where, limit)
    require(all(exact(value) > 0 for value, _ in weighted(resource["tail"], where, limit)),
            where, "tail lengths must be positive")


def validate_approach(resource: dict, where: str, limit: int) -> None:
    arrival = resource["arrival"]
    roles = {arrival["bass"]["role"], arrival["upper"]["role"]}
    profiles = resource["approach"]
    mapping(profiles, " ".join(sorted(roles)), where)
    for profile in profiles.values():
        mapping(profile, "register events arrival_motion", where)
        require(profile["arrival_motion"] in MOTIONS, where, "invalid cadence arrival motion")
        validate_trajectory({"register": profile["register"], "profiles": {"approach": profile["events"]}}, where, limit)
