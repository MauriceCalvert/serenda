"""The gates every hand-written or mined YAML artefact passes on load (A007: one home).

`exact_keys`: a mapping carries exactly its required keys, plus any of its optional ones -- a missing
key and an extra key are both refused, naming the source and the sets (external data is faulty until
proved otherwise). `assert_population_floor`: a population under `HULL_MIN_POPULATION` is refused
unless a `floor_exception` ruling is stamped beside it.

Promoted from `planner.register_frame_load` (its `_exact` and its inline floor gate) when the texture
presets became their second reader (prelude_voices.md S10 S1.0 C4); the messages are the register
frame's own. The typed-value gates -- a finite `number`, an `optional` one, a `count`, an `ascending` row --
joined them when the register frame took its rank schema (S1.0 C9). `unique_yaml` parses YAML refusing a
duplicate mapping key, which PyYAML's own loaders keep silently, the last one winning (S1.0 C15).
"""
import math

import yaml

from common.constants import HULL_MIN_POPULATION


def exact_keys(*, raw: object, keys: frozenset[str], source: str,
               optional: frozenset[str] = frozenset()) -> dict:
    """*raw* as a dict, refused unless it carries every key of *keys* and nothing outside *keys* | *optional*."""
    assert isinstance(raw, dict), f"{source}: expected a mapping, got {type(raw).__name__}"
    present = set(raw)
    assert keys <= present <= keys | optional, (
        f"{source}: keys {sorted(present)} != required {sorted(keys)}"
        f"{' (optional ' + str(sorted(optional)) + ')' if optional else ''}")
    return raw


def assert_population_floor(*, population: int, floor_exception: str | None, source: str) -> None:
    """Refuse a population under the hull floor unless a floor_exception ruling is stamped."""
    assert population >= HULL_MIN_POPULATION or floor_exception, (
        f"{source}: population {population} < HULL_MIN_POPULATION {HULL_MIN_POPULATION} and no "
        f"floor_exception ruling stamped")


def number(*, raw: object, source: str) -> float:
    assert isinstance(raw, (int, float)) and not isinstance(raw, bool) and math.isfinite(raw), (
        f"{source}: expected a finite number, got {raw!r}")
    return float(raw)


def optional(*, raw: object, source: str) -> float | None:
    return None if raw is None else number(raw=raw, source=source)


def count(*, raw: object, source: str) -> int:
    assert isinstance(raw, int) and not isinstance(raw, bool) and raw >= 0, f"{source}: expected a count, got {raw!r}"
    return raw


def ascending(*, raw: object, length: int, source: str) -> tuple[float, ...]:
    assert isinstance(raw, list) and len(raw) == length, f"{source}: expected {length} numbers, got {raw!r}"
    values = tuple(number(raw=v, source=f"{source}[{i}]") for i, v in enumerate(raw))
    assert list(values) == sorted(values), f"{source}: must ascend, got {list(values)}"
    return values


_MERGE_TAG: str = "tag:yaml.org,2002:merge"


class _UniqueKeyLoader(yaml.SafeLoader):
    """SafeLoader that refuses a duplicate key in any mapping. A `<<` merge key is not a key: it is left to
    PyYAML's own merge, where an explicit key overriding a merged one is the point."""

    def construct_mapping(self, node: yaml.MappingNode, deep: bool = False) -> dict:
        seen: list[object] = []
        for key_node, _value in node.value:
            if key_node.tag == _MERGE_TAG:
                continue
            key = self.construct_object(key_node, deep=deep)
            assert key not in seen, (
                f"{key_node.start_mark.name} line {key_node.start_mark.line + 1}: duplicate key {key!r} -- a "
                f"repeated key silently overrides the first; keep one")
            seen.append(key)
        return super().construct_mapping(node, deep=deep)


def unique_yaml(*, text: str, source: str) -> object:
    """*text* parsed as YAML (safe), refused if any mapping repeats a key; *source* names the refusal."""
    loader = _UniqueKeyLoader(text)
    loader.name = source          # the Mark every refusal names
    data = loader.get_single_data()
    loader.dispose()
    return data
