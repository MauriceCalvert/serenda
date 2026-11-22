"""Read the isolated version-1 grammar and verify its resource closure."""
from dataclasses import dataclass, field
from pathlib import Path
from re import fullmatch
from types import MappingProxyType
from typing import Mapping


from .tree_values import canonical, require
from .tree_yaml import read

RESOURCE_FIELDS = {
    "motif_rules": "rhythms first_degrees steps accents lengths",
    "harmonic_rules": "entrances exits transitions slot_lengths key_edges pivots",
    "role_rules": "registers relations anchor_kinds weights",
    "cadence_rules": "kind_name lead_in arrival tail",
    "trajectory_rules": "register profiles",
}


def mapping(value: object, keys: str, where: str) -> None:
    require(isinstance(value, Mapping) and set(value) == set(keys.split()), where,
            f"expected fields {keys}, got {value!r}")


def named(value: object, where: str) -> None:
    require(isinstance(value, str) and fullmatch(r"[a-z][a-z0-9_]*", value), where,
            f"invalid name {value!r}")


def positive(value: object, where: str) -> None:
    require(type(value) is int and value > 0, where, f"expected positive integer, got {value!r}")


def weighted(rows: object, where: str, limit: int) -> list[tuple]:
    require(isinstance(rows, (list, tuple)) and 0 < len(rows) <= limit, where,
            "expected a nonempty bounded weighted domain")
    result = []
    seen = set()
    for row in rows:
        mapping(row, "value weight", where)
        positive(row["weight"], where)
        key = canonical(row["value"])
        require(key not in seen, where, f"duplicate weighted option {key}")
        seen.add(key)
        result.append((row["value"], row["weight"]))
    return result


def freeze(value: object) -> object:
    if isinstance(value, Mapping):
        return MappingProxyType({key: freeze(child) for key, child in value.items()})
    if isinstance(value, (tuple, list)):
        return tuple(freeze(child) for child in value)
    return value


@dataclass(frozen=True)
class GenreGrammar:
    data: Mapping
    digest: str
    sources: Mapping = field(default_factory=dict)


@dataclass(frozen=True)
class ResourceStore:
    data: Mapping
    digests: Mapping


def load_grammar(path: Path) -> tuple[GenreGrammar, ResourceStore]:
    data, digest, source = read(path)
    where = str(path)
    mapping(data, "version genre limits resources variants", where)
    require(type(data["version"]) is int and data["version"] == 1, where, "expected version 1")
    named(data["genre"], where)
    mapping(data["limits"], "max_nodes max_steps max_domain max_states max_denominator", where)
    for value in data["limits"].values():
        positive(value, where)
    resources, digests = read_resources(data, path.parent.resolve())
    require(isinstance(data["variants"], dict) and data["variants"], where, "missing variants")
    grammar = GenreGrammar(freeze(data), digest, freeze(source))
    store = ResourceStore(freeze(resources), freeze(digests))
    from .tree_variant import validate_variant
    from .schema import inspect_variant

    for name, variant in grammar.data["variants"].items():
        named(name, where)
        validate_variant(variant, name, data["limits"]["max_domain"])
        inspect_variant(variant, name, store)
    return grammar, store





def read_resources(data: dict, root: Path) -> tuple[dict, dict]:
    from .tree_resource_schema import validate_resource

    resources, digests = {}, {}
    where = str(root)
    for name, spec in data["resources"].items():
        named(name, where)
        mapping(spec, "kind file sha256", where)
        kind = spec["kind"]
        require(kind in RESOURCE_FIELDS, name, f"unknown resource kind {kind!r}")
        require(isinstance(spec["file"], str), name, "resource path must be a string")
        target = (root / spec["file"]).resolve()
        components = spec["file"].split("/")
        require(target.is_relative_to(root) and not Path(spec["file"]).is_absolute()
                and not any(part in ("", ".", "..") for part in components)
                and not any(c in spec["file"] for c in "\\:"), name, "invalid resource path")
        resource, raw_hash, _ = read(target)
        require(raw_hash == spec["sha256"], name, f"resource digest mismatch ({raw_hash})")
        extensions = {"cadence_rules": ("preparation", "approach"), "motif_rules": ("net_degrees",)}
        optional = "".join(f" {field}" for field in extensions.get(kind, ()) if field in resource)
        mapping(resource, f"version kind {RESOURCE_FIELDS[kind]}{optional}", str(target))
        require(resource["version"] == 1 and resource["kind"] == kind, name, "wrong resource schema")
        validate_resource(resource, name, data["limits"]["max_domain"])
        resources[name], digests[name] = resource, raw_hash
    return resources, digests
