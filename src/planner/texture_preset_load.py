"""Load a genre's TEXTURE PRESET (prelude_voices.md S4.3, S10 S1.0 C4) from
`data/grammars/device_schedule/textures/<name>.yaml`, refusing any defect by name.

The file is external data, so every key is checked exactly (a missing key, an extra key and a repeated
key are all refused, `common.artefact_gates.exact_keys` / `unique_yaml`), the schema token and the file's own name must agree with
what was asked for, and every value is validated by the domain types (`TextureClock`, `TexturePreset`):
an unknown tenure law, a population that is neither a reference nor rows, an empty population, rows
under the hull floor without a `floor_exception` ruling, a reference to no home. The hand-off key (`handoffs`,
figure_memory.md S5) is parsed and refused by `planner.texture_preset_handoffs`, its one home.

`assert_tenure_law` is the Form's side of the contract: each Form runs one tenure law and asserts the
preset names it, so a preset handed to the wrong Form is refused before any bar is owned.
"""
import math
from pathlib import Path

from common.artefact_gates import exact_keys, unique_yaml
from common.domain import Scoring
from common.domain_register import RegisterFrame
from common.domain_seat_targets import SeatTargets
from common.domain_texture_preset import OwnerSelectors, TextureClock, TexturePreset
from common.seat_targets_load import load_seat_target_table, piece_seat_targets
from planner.figure_rhythm_load import load_figure_rhythm
from planner.texture_preset_handoffs import handoffs

_TEXTURES_DIR: Path = Path(__file__).resolve().parents[2] / "data" / "grammars" / "device_schedule" / "textures"
_SCHEMA: str = "texture_preset"
_TOP_KEYS = frozenset({"schema", "name", "voice_count", "contract", "clock", "devices", "holders", "owners",
                       "pre_cadence_gather", "figure_entry", "figure_carry", "seat_targets", "provenance",
                       "handoffs"})
_OWNER_KEYS = frozenset({"rotation", "pedal", "develop", "spin", "migration"})
_CLOCK_KEYS = frozenset({"law", "population"})
_REFERENCE_KEYS = frozenset({"reference"})
_ROWS_KEYS = frozenset({"rows"})
# The OPTIONAL key: the owner causes whose turn runs two parts at once (A3b); absent, the preset plans no co-run.
_CO_RUN_KEY: str = "co_run_causes"
# The OPTIONAL key: the running figure's sectional-rhythm grammar, loaded (so validated) here; absent, none.
_FIGURE_RHYTHM_KEY: str = "figure_rhythm"
_CACHE: dict[str, TexturePreset] = {}


def load_texture_preset(*, name: str) -> TexturePreset:
    """The preset `<name>.yaml`, validated; loaded once per name."""
    if name not in _CACHE:
        _CACHE[name] = _load(name=name)
    return _CACHE[name]


def texture_seat_targets(*, texture: str, scoring: Scoring, frame: RegisterFrame | None) -> SeatTargets:
    """The seat targets preset *texture* names (S3.3), resolved on the formation *scoring* was built from. Where the
    table names no target for a part -- an inner part, no owner selector names it (`register.span_frame.seat_target`)
    -- EVERY part sits at its drawn HOME, the piece's register *frame* (KB3.6a: drawn before the spans,
    `formal_planner`), with no principal lift: the homes already order the parts, and an octave lift onto a home would
    cross them. A table naming every part (N=2) is the table."""
    table: SeatTargets = piece_seat_targets(name=load_texture_preset(name=texture).seat_targets, scoring=scoring)
    if all(target is not None for target in table.by_part):
        return table
    assert frame is not None and set(frame.home) == set(range(len(table.by_part))), (
        f"seat targets {table.name!r} name no target for parts "
        f"{[p for p, t in enumerate(table.by_part) if t is None]}, which sit at their drawn homes -- but the piece "
        f"draws no register frame over every part (frame homes {sorted(frame.home) if frame else None}); a genre "
        f"seating an inner part on the spun path declares a register_slice whose artefact rows its parts claim")
    return SeatTargets(name=f"{table.name}+frame_homes",
                       by_part=tuple(round(frame.home[p].centre) for p in range(len(table.by_part))), principal_lift=0)


def assert_tenure_law(*, texture: str, laws: frozenset[str], form: str) -> str:
    """The tenure law preset *texture*'s clock names, refused where *form* cannot run it (*laws*, its set)."""
    named: str = load_texture_preset(name=texture).clock.law
    assert named in laws, (
        f"texture preset {texture!r} names tenure law {named!r}, but the {form} Form runs {sorted(laws)}; "
        f"the genre file names a preset built for another Form")
    return named


def _load(*, name: str) -> TexturePreset:
    assert name and "/" not in name and "\\" not in name and name not in (".", ".."), (
        f"texture preset name {name!r} must be ONE file name under {_TEXTURES_DIR}: `/`, a backslash, `.` and "
        f"`..` are refused")
    path: Path = _TEXTURES_DIR / f"{name}.yaml"
    assert path.exists(), (
        f"no texture preset {name!r} at {path}: the genre's `texture:` must name one of "
        f"{sorted(p.stem for p in _TEXTURES_DIR.glob('*.yaml'))}")
    src: str = str(path)
    raw: dict = exact_keys(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=src), keys=_TOP_KEYS,
                           optional=frozenset({_CO_RUN_KEY, _FIGURE_RHYTHM_KEY}),
                           source=src)
    assert raw["schema"] == _SCHEMA and raw["name"] == name, (
        f"{src}: schema {raw['schema']!r} / name {raw['name']!r} must be {_SCHEMA!r} / {name!r} (the file's own name)")
    assert isinstance(raw["voice_count"], int) and not isinstance(raw["voice_count"], bool), (
        f"{src}: voice_count {raw['voice_count']!r} is not an integer")
    return TexturePreset(
        name=name, voice_count=raw["voice_count"], contract=_text(raw=raw, key="contract", source=src),
        clock=_clock(raw=raw["clock"], source=f"{src} clock"), devices=_text(raw=raw, key="devices", source=src),
        holders=_text(raw=raw, key="holders", source=src), owners=_owners(raw=raw["owners"], source=f"{src} owners"),
        pre_cadence_gather=_text(raw=raw, key="pre_cadence_gather", source=src),
        figure_entry=_text(raw=raw, key="figure_entry", source=src),
        figure_carry=_text(raw=raw, key="figure_carry", source=src),
        seat_targets=load_seat_target_table(name=_text(raw=raw, key="seat_targets", source=src)).name,
        provenance=_text(raw=raw, key="provenance", source=src).strip(),
        handoffs=handoffs(raw=raw["handoffs"], voice_count=raw["voice_count"], source=f"{src} handoffs"),
        co_run_causes=_co_run_causes(raw=raw.get(_CO_RUN_KEY, []), source=src),
        figure_rhythm=(load_figure_rhythm(name=_text(raw=raw, key=_FIGURE_RHYTHM_KEY, source=src)).name
                       if _FIGURE_RHYTHM_KEY in raw else ""))


def _owners(*, raw: object, source: str) -> OwnerSelectors:
    owners: dict = exact_keys(raw=raw, keys=_OWNER_KEYS, source=source)
    rotation: object = owners["rotation"]
    assert isinstance(rotation, list) and all(isinstance(s, str) for s in rotation), (
        f"{source}: `rotation` must be a list of owner selectors, got {rotation!r}")
    return OwnerSelectors(rotation=tuple(rotation), pedal=_text(raw=owners, key="pedal", source=source),
                          develop=_text(raw=owners, key="develop", source=source),
                          spin=_text(raw=owners, key="spin", source=source),
                          migration=_text(raw=owners, key="migration", source=source), source=source)


def _co_run_causes(*, raw: object, source: str) -> frozenset[str]:
    """The preset's co-run causes: a list of distinct names (refused otherwise); the domain type checks each."""
    assert isinstance(raw, list) and all(isinstance(c, str) for c in raw) and len(set(raw)) == len(raw), (
        f"{source}: `{_CO_RUN_KEY}` must be a list of distinct owner-cause names, got {raw!r}")
    return frozenset(raw)


def _text(*, raw: dict, key: str, source: str) -> str:
    """*raw[key]*, refused unless it is a string: YAML reads an empty value as None and a bare token as a
    number or a bool, and stringifying either would forge a valid-looking value ('None', 'True')."""
    value: object = raw[key]
    assert isinstance(value, str), f"{source}: `{key}` must be text, got {value!r}"
    return value


def _clock(*, raw: object, source: str) -> TextureClock:
    clock: dict = exact_keys(raw=raw, keys=_CLOCK_KEYS, source=source)
    population: object = clock["population"]
    assert isinstance(population, dict) and ("reference" in population) != ("rows" in population), (
        f"{source}: population must be a mapping with EITHER `reference:` (the home it reads) OR `rows:` "
        f"(measured values), got {population!r}")
    if "reference" in population:
        exact_keys(raw=population, keys=_REFERENCE_KEYS, source=f"{source} population")
        return TextureClock(law=_text(raw=clock, key="law", source=source),
                            population_reference=_text(raw=population, key="reference", source=source),
                            population_rows=(), floor_exception=None, source=source)
    exact_keys(raw=population, keys=_ROWS_KEYS, source=f"{source} population",
               optional=frozenset({"floor_exception"}))
    rows: object = population["rows"]
    assert isinstance(rows, list) and all(
        isinstance(r, (int, float)) and not isinstance(r, bool) and math.isfinite(r) for r in rows), (
        f"{source}: population rows must be a list of finite numbers, got {rows!r}")
    return TextureClock(law=_text(raw=clock, key="law", source=source), population_reference="",
                        population_rows=tuple(float(r) for r in rows),
                        floor_exception=(_text(raw=population, key="floor_exception", source=source)
                                         if "floor_exception" in population else None),
                        source=source)
