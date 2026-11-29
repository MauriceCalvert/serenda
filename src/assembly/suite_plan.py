"""A suite's PLAN, read off its data (data/taxonomy/suites.yaml, A003): the movements an assembly occasion composes,
split out of `assembly.suite_composer` at the M008 gate.

A suite entry is EITHER a bare list of genre-preset names (the classic form) OR a mapping ``{consort, movements}``
where a movement is ``{genre, tempo?, ... per-movement brief overrides}``; the bare list is the degenerate mapping: no
consort, no overrides. A mapping may also state ``home_key``, the Composer's default work key (`assembly.suite_home_key`). A mapping may name ``chains`` instead of ``movements``: named movement lists, ONE drawn per work
by its seed (`_drawn`; the capriccio work's structure, docs/Tier3_Design/toccata/toccata_implement.md S4g, the
operator's *"different seeds should produce toccatas with different structures"*). Defensive: external data is faulty
until proven otherwise; every refusal names the file, the suite and the key.
"""

import random
from dataclasses import dataclass, field
from pathlib import Path

from planner.key_planner import is_major, key_above

import yaml

from common.constants import TAXONOMY_DIR

SUITES_PATH: Path = TAXONOMY_DIR / "suites.yaml"
# Movement-mapping keys that are NOT brief overrides: `genre` is the preset name
# and `tempo` is threaded through compose()'s tempo_bpm param. Everything else in a
# movement mapping is overlaid onto the movement's brief (opening_octave,
# harmonic_rhythm, scope, ...).
_MOVEMENT_RESERVED: frozenset[str] = frozenset({"genre", "tempo", "head_from", "relative_key"})
# The keys a suite MAPPING may carry: a stale one is refused, never silently ignored (L021).
_SUITE_MAPPING_KEYS: frozenset[str] = frozenset({"consort", "consort_layout", "movements", "chains", "home_key"})
# A suite of CHAINS composes ONE named movement list per work, drawn by the work's seed on this salt, each chain weighed
# equal (no share of Bach's seven is the target).
_CHAIN_SALT: int = 0xC4A1


@dataclass(frozen=True)
class MovementSpec:
    """One planned movement: the genre preset, an optional per-movement tempo
    override (crotchet BPM), and any extra brief fields to overlay (opening_octave,
    harmonic_rhythm, scope, ...)."""

    genre: str
    tempo: int | None = None
    overrides: dict = field(default_factory=dict)
    relative_key: dict[str, tuple[int, str]] = field(default_factory=dict)
    head_from: object = None        # `head_from:` as written (None: the movement draws its subject as before)


    def home_key(self, work_key: str) -> str:
        """Resolve this movement's key from the work tonic and mode."""
        if not self.relative_key:
            return work_key
        mode = "major" if is_major(key=work_key) else "minor"
        interval, target_mode = self.relative_key[mode]
        return key_above(key=work_key, interval=interval, minor=target_mode == "minor")


@dataclass(frozen=True)
class SuitePlan:
    """The parsed suite: the shared consort binding (None: none), the ordered movement specs and, for a suite of
    `chains`, the chain drawn."""

    consort: str | None
    movements: tuple[MovementSpec, ...]
    chain: str | None = None
    consort_layout: str | None = None


def _drawn(spec: dict, *, occasion: str, seed: int | None) -> tuple[object, str | None]:
    """A suite mapping's movement list and the chain it was drawn as: its `movements`, or ONE of its `chains` by *seed*
    (`_CHAIN_SALT`, each chain weighed equal)."""
    chains: object = spec.get("chains")
    assert (chains is None) != ("movements" not in spec), (
        f"{SUITES_PATH.name}: {occasion!r} names `movements` or `chains`, exactly one")
    if chains is None:
        return spec.get("movements"), None
    assert isinstance(chains, dict) and chains and all(isinstance(k, str) for k in chains), (
        f"{SUITES_PATH.name}: {occasion!r} chains must be a non-empty mapping of named movement lists")
    assert seed is not None, f"{SUITES_PATH.name}: {occasion!r} draws a chain per work: the work's seed is needed"
    name: str = random.Random(seed + _CHAIN_SALT).choice(sorted(chains))
    return chains[name], name


def _relative_keys(raw: object, *, occasion: str) -> dict[str, tuple[int, str]]:
    if raw is None:
        return {}
    modes = {"major", "minor"}
    assert isinstance(raw, dict) and set(raw) == modes, f"{occasion}: relative_key needs major and minor mappings"
    result: dict[str, tuple[int, str]] = {}
    for mode, target in raw.items():
        assert isinstance(target, list) and len(target) == 2, f"{occasion}: relative_key {mode} needs [semitones, mode]"
        interval, target_mode = target
        assert type(interval) is int and 0 <= interval < 12 and target_mode in ("major", "minor"), (
            f"{occasion}: relative_key {mode} needs 0-11 semitones and a major or minor mode")
        result[mode] = interval, target_mode
    return result


def _parse_movement(entry: object, occasion: str) -> MovementSpec:
    """Parse one movement entry: a bare string (genre, no overrides) or a mapping
    with a `genre` (+ optional `tempo` + brief overrides)."""
    if isinstance(entry, str):
        return MovementSpec(genre=entry)
    assert isinstance(entry, dict) and "genre" in entry, (
        f"{SUITES_PATH.name}: {occasion!r} movement {entry!r} must be a genre "
        f"name or a mapping with a `genre` key"
    )
    tempo_raw: object = entry.get("tempo")
    assert tempo_raw is None or isinstance(tempo_raw, int), (
        f"{SUITES_PATH.name}: {occasion!r} movement {entry['genre']!r} tempo "
        f"must be an int (crotchet BPM), got {tempo_raw!r}"
    )
    overrides: dict = {k: v for k, v in entry.items() if k not in _MOVEMENT_RESERVED}
    return MovementSpec(
        genre=str(entry["genre"]), tempo=tempo_raw, overrides=overrides, head_from=entry.get("head_from"),
        relative_key=_relative_keys(entry.get("relative_key"), occasion=occasion),
    )


def load_suite_plan(occasion: str, *, seed: int | None = None, path: Path | None = None) -> SuitePlan:
    """The parsed suite plan for an assembly occasion (module docstring): a suite of chains draws by the work's *seed*.
    *path* names another suites file (a test's fixture); the shipped one by default."""
    source: Path = SUITES_PATH if path is None else path
    assert source.exists(), f"suite movement data not found: {source}"
    with source.open(encoding="utf-8") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict) and isinstance(data.get("suites"), dict), (
        f"{source.name} must be a mapping with a `suites:` mapping"
    )
    suites: dict = data["suites"]
    assert occasion in suites, (
        f"no movement sequence for assembly occasion {occasion!r}; known: "
        f"{sorted(suites)}. Add it to {source.name}."
    )
    spec: object = suites[occasion]
    chain: str | None = None
    consort_layout: str | None = None
    if isinstance(spec, list):
        movements_raw: object = spec
        consort: str | None = None
    else:
        assert isinstance(spec, dict), (
            f"{source.name}: {occasion!r} must be a movement list or a mapping "
            f"with `movements:`, got {type(spec).__name__}"
        )
        stale: list[str] = sorted(str(k) for k in set(spec) - _SUITE_MAPPING_KEYS)
        assert not stale, (
            f"{source.name}: {occasion!r} sets key(s) {stale}; a suite mapping names only "
            f"{sorted(_SUITE_MAPPING_KEYS)} (the retired `instrumentation:` list: name a `consort:`)"
        )
        movements_raw, chain = _drawn(spec, occasion=occasion, seed=seed)
        consort = spec.get("consort")
        consort_layout = spec.get("consort_layout")
        assert consort_layout is None or (type(consort_layout) is str and consort), (
            f"{source.name}: {occasion!r} consort_layout requires a named consort and a layout name.")
        assert consort is None or isinstance(consort, str), (
            f"{source.name}: {occasion!r} consort must be a stem, got {consort!r}"
        )
    assert isinstance(movements_raw, list) and movements_raw, (
        f"{source.name}: {occasion!r} must list at least one movement genre"
    )
    return SuitePlan(consort=consort, movements=tuple(_parse_movement(m, occasion) for m in movements_raw),
                     chain=chain, consort_layout=consort_layout)


def movement_genres(occasion: str, *, seed: int | None = None) -> list[str]:
    """The ordered movement genres for an assembly occasion: the genre-name projection of the suite plan, for every
    suite form (a suite of chains needs the work's *seed*)."""
    return [m.genre for m in load_suite_plan(occasion, seed=seed).movements]


def drawn_chain(occasion: str, *, seed: int) -> str | None:
    """The chain a suite of `chains` draws for the work's *seed* (None for a suite of one movement list)."""
    return load_suite_plan(occasion, seed=seed).chain
