"""The two gates every hand-written or mined YAML artefact passes on load (A007: one home).

`exact_keys`: a mapping carries exactly its required keys, plus any of its optional ones -- a missing
key and an extra key are both refused, naming the source and the sets (external data is faulty until
proved otherwise). `assert_population_floor`: a population under `HULL_MIN_POPULATION` is refused
unless a `floor_exception` ruling is stamped beside it.

Promoted from `planner.register_frame_load` (its `_exact` and its inline floor gate) when the texture
presets became their second reader (prelude_voices.md S10 S1.0 C4); the messages are the register
frame's own.
"""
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
