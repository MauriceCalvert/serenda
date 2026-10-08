"""Compose a suite / partita: a sequence of movements in a shared home key.

genre_taxonomy.md Phase 5 (ruled S9.4, in scope). An assembly occasion is a
container ABOVE the Form axis: it composes each movement genre in turn (via the
shared compose() driver -- no model surgery), binding them with KEY UNITY (one home
key across the whole set) and INTER-MOVEMENT CONTRAST (the movements are distinct
occasions/forms, so their textures and metres differ). The movement list is data
(data/taxonomy/suites.yaml, A003), so a new assembly ordering is a YAML edit.

A suite entry is EITHER a bare list of genre-preset names (the classic form) OR a
mapping ``{consort, movements}`` where a movement is ``{genre, tempo?, ...
per-movement brief overrides}``. The mapping form binds ONE consort across the
whole set (so every movement is scored for the same instruments -- compass clamp +
GM programs) and tunes each movement's tempo / knobs WITHOUT editing the shared
genre presets. The bare list is the degenerate mapping: no consort, no overrides.

Determinism (A005): each movement is composed at ``seed + index * salt`` -- a
distinct, reproducible seed per movement, so the movements differ but the whole
suite re-renders identically.
"""

from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

import yaml

from assembly.assembly_presets import assert_movements_composable
from assembly.opening_cell import opening_cell
from common.constants import HUMANISATION_DEFAULT_STYLE, TAXONOMY_DIR
from driver import ComposeResult, compose
from driver_scoring import GENRES_DIR

_SUITES_PATH: Path = TAXONOMY_DIR / "suites.yaml"
# Decorrelates each movement's seed from its neighbours (A005): a distinct,
# reproducible per-movement stream from the one suite seed.
_SEED_MOVEMENT_SALT: int = 1009
# Movement-mapping keys that are NOT brief overrides: `genre` is the preset name
# and `tempo` is threaded through compose()'s tempo_bpm param. Everything else in a
# movement mapping is overlaid onto the movement's brief (opening_octave,
# harmonic_rhythm, scope, ...).
_MOVEMENT_RESERVED: frozenset[str] = frozenset({"genre", "tempo", "head_from"})
# A movement's `head_from: opening` hands it the work's OPENING CELL, read off the first movement as composed
# (`assembly.opening_cell`), as its brief's `opening_cell` (toccata_implement.md S4c item 8).
_HEAD_FROM_OPENING: str = "opening"
# The keys a suite MAPPING may carry: a stale one is refused, never silently ignored (L021).
_SUITE_MAPPING_KEYS: frozenset[str] = frozenset({"consort", "movements"})


@dataclass(frozen=True)
class Movement:
    """One composed movement of an assembly."""

    index: int          # 1-based movement number
    occasion: str       # the movement's genre/occasion (e.g. "allemande")
    result: ComposeResult


@dataclass(frozen=True)
class SuiteResult:
    """A composed suite / partita: its ordered movements in one home key."""

    occasion: str       # "suite" | "partita" | ...
    home_key: str
    movements: list[Movement]


@dataclass(frozen=True)
class _MovementSpec:
    """One planned movement: the genre preset, an optional per-movement tempo
    override (crotchet BPM), and any extra brief fields to overlay (opening_octave,
    harmonic_rhythm, scope, ...)."""

    genre: str
    tempo: int | None = None
    overrides: dict = field(default_factory=dict)
    head_from: object = None        # `head_from:` as written (None: the movement draws its subject as before)


@dataclass(frozen=True)
class _SuitePlan:
    """The parsed suite: the shared consort binding (None: none) and the ordered movement specs."""

    consort: str | None
    movements: tuple[_MovementSpec, ...]


def _parse_movement(entry: object, occasion: str) -> _MovementSpec:
    """Parse one movement entry: a bare string (genre, no overrides) or a mapping
    with a `genre` (+ optional `tempo` + brief overrides). Defensive: external data
    is faulty until proven otherwise."""
    if isinstance(entry, str):
        return _MovementSpec(genre=entry)
    assert isinstance(entry, dict) and "genre" in entry, (
        f"{_SUITES_PATH.name}: {occasion!r} movement {entry!r} must be a genre "
        f"name or a mapping with a `genre` key"
    )
    tempo_raw: object = entry.get("tempo")
    assert tempo_raw is None or isinstance(tempo_raw, int), (
        f"{_SUITES_PATH.name}: {occasion!r} movement {entry['genre']!r} tempo "
        f"must be an int (crotchet BPM), got {tempo_raw!r}"
    )
    overrides: dict = {k: v for k, v in entry.items() if k not in _MOVEMENT_RESERVED}
    return _MovementSpec(
        genre=str(entry["genre"]), tempo=tempo_raw, overrides=overrides, head_from=entry.get("head_from"),
    )


def _load_suite_plan(occasion: str) -> _SuitePlan:
    """The parsed suite plan for an assembly occasion (data-driven). Accepts the
    bare-list form and the ``{consort, movements}`` mapping form."""
    assert _SUITES_PATH.exists(), f"suite movement data not found: {_SUITES_PATH}"
    with _SUITES_PATH.open(encoding="utf-8") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict) and isinstance(data.get("suites"), dict), (
        f"{_SUITES_PATH.name} must be a mapping with a `suites:` mapping"
    )
    suites: dict = data["suites"]
    assert occasion in suites, (
        f"no movement sequence for assembly occasion {occasion!r}; known: "
        f"{sorted(suites)}. Add it to {_SUITES_PATH.name}."
    )
    spec: object = suites[occasion]

    if isinstance(spec, list):
        movements_raw: object = spec
        consort: str | None = None
    else:
        assert isinstance(spec, dict), (
            f"{_SUITES_PATH.name}: {occasion!r} must be a movement list or a mapping "
            f"with `movements:`, got {type(spec).__name__}"
        )
        stale: list[str] = sorted(str(k) for k in set(spec) - _SUITE_MAPPING_KEYS)
        assert not stale, (
            f"{_SUITES_PATH.name}: {occasion!r} sets key(s) {stale}; a suite mapping names only "
            f"{sorted(_SUITE_MAPPING_KEYS)} (the retired `instrumentation:` list: name a `consort:`)"
        )
        movements_raw = spec.get("movements")
        consort = spec.get("consort")
        assert consort is None or isinstance(consort, str), (
            f"{_SUITES_PATH.name}: {occasion!r} consort must be a stem, got {consort!r}"
        )

    assert isinstance(movements_raw, list) and movements_raw, (
        f"{_SUITES_PATH.name}: {occasion!r} must list at least one movement genre"
    )
    movements: tuple[_MovementSpec, ...] = tuple(
        _parse_movement(m, occasion) for m in movements_raw
    )
    return _SuitePlan(consort=consort, movements=movements)


def _movement_genres(occasion: str) -> list[str]:
    """The ordered movement genres for an assembly occasion (data-driven). The
    genre-name projection of the suite plan -- the stable list-of-names surface the
    assembly test and any name-only caller depend on, for both suite forms."""
    return [m.genre for m in _load_suite_plan(occasion).movements]


def compose_suite(
    *,
    occasion: str,
    home_key: str,
    seed: int = 42,
    output_dir: Path | None = None,
    tempo_bpm: int | None = None,
    humanise_profile: str | None = HUMANISATION_DEFAULT_STYLE,
    trace: bool = True,
    seeds: tuple[int | None, ...] | None = None,
    consorts: tuple[str | None, ...] | None = None,
) -> SuiteResult:
    """Compose every movement of *occasion* in the shared *home_key*. Each
    movement is a full compose() in its own subfolder (when output_dir is given),
    at a per-movement seed, scored for the suite's shared consort
    and with its per-movement tempo + brief overrides applied. Returns the ordered
    movements. *seeds* and *consorts*, one entry a movement, name a movement's seed or
    consort outright where an entry is not None (the caller's explicit choice: a fugue whose
    salted seed its planner refuses, or a fugue for four players on the one harpsichord,
    toccata.md S6o.2-S6o.3); every other movement takes the salted seed and the suite's consort."""
    plan: _SuitePlan = _load_suite_plan(occasion)
    for named, per in (("seeds", seeds), ("consorts", consorts)):
        assert per is None or len(per) == len(plan.movements), (
            f"assembly {occasion!r}: {len(per or ())} explicit {named} for its movements -- one entry a movement")
    # PARKED suites refuse here, before any movement composes (operator ruling 2026-09-15, #0375).
    assert_movements_composable(genres=tuple(m.genre for m in plan.movements), occasion=occasion,
                                genres_dir=GENRES_DIR)
    movements: list[Movement] = []
    for i, mvt in enumerate(plan.movements):
        mvt_out: Path | None = (
            output_dir / f"{i + 1}_{mvt.genre}" if output_dir is not None else None
        )
        brief_dict: dict = {
            "genre": mvt.genre,
            "home_key": home_key,
            "seed": seed + i * _SEED_MOVEMENT_SALT if seeds is None or seeds[i] is None else seeds[i],
            **mvt.overrides,
        }
        assert mvt.head_from in (None, _HEAD_FROM_OPENING) and (mvt.head_from is None or movements), (
            f"{_SUITES_PATH.name}: {occasion!r} movement {mvt.genre!r} head_from {mvt.head_from!r}: the one source "
            f"is {_HEAD_FROM_OPENING!r}, read off a movement composed before it")
        if mvt.head_from is not None:
            first: ComposeResult = movements[0].result
            assert first.brief is not None, f"{occasion!r}: the first movement's brief is needed for its metre"
            brief_dict["opening_cell"] = list(opening_cell(first.notes, home_key=home_key,
                                                           beat=Fraction(1, first.brief.metre[1])))
            # ... and the subjects the earlier movements played, so each states its own (toccata_implement.md S4e).
            brief_dict["avoid_subjects"] = [m.result.drawn_subject for m in movements if m.result.drawn_subject]
        # The suite's ONE consort binds every movement (compass clamp + GM programs).
        if plan.consort is not None:
            brief_dict["consort"] = plan.consort
        if consorts is not None and consorts[i] is not None:
            brief_dict["consort"] = consorts[i]
        # A per-movement tempo overrides the global suite tempo (which itself
        # overrides the genre's own); None falls through to the genre default.
        movement_tempo: int | None = mvt.tempo if mvt.tempo is not None else tempo_bpm
        result: ComposeResult = compose(
            brief_dict=brief_dict,
            output_dir=mvt_out,
            tempo_bpm=movement_tempo,
            trace=trace,
            humanise_profile=humanise_profile,
        )
        movements.append(Movement(index=i + 1, occasion=mvt.genre, result=result))
    return SuiteResult(occasion=occasion, home_key=home_key, movements=movements)
