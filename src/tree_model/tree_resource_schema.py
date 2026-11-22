"""Validate the finite domains in each authored resource kind."""
from .loader import mapping, weighted
from .tree_values import exact, require

def validate_resource(resource: dict, where: str, limit: int) -> None:
    validators = {"motif_rules": motif, "harmonic_rules": harmonic, "cadence_rules": cadence}
    validate = validators.get(resource["kind"])
    if validate is not None:
        validate(resource, where, limit)


def motif(resource: dict, where: str, limit: int) -> None:
    mapping(resource["accents"], "required_phase require_chord_tone", where)
    phases = {exact(value) for value in resource["accents"]["required_phase"]}
    lengths = {exact(value) for value, _ in weighted(resource["lengths"], where, limit)}
    weighted(resource["first_degrees"], where, limit)
    weighted(resource["steps"], where, limit)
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
    for rows in resource["transitions"].values():
        weighted(rows, where, limit)
    require(all(exact(value) > 0 for value, _ in weighted(resource["slot_lengths"], where, limit)),
            where, "slot lengths must be positive")


def cadence(resource: dict, where: str, limit: int) -> None:
    weighted(resource["lead_in"], where, limit)
    require(all(exact(value) > 0 for value, _ in weighted(resource["tail"], where, limit)),
            where, "tail lengths must be positive")
