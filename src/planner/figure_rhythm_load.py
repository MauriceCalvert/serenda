"""Load a figure sectional-rhythm grammar from `data/grammars/device_schedule/figure_rhythms/<name>.yaml`,
refusing any defect by name: exact keys, the schema token and the file's own name, every note value a member of
the duration vocabulary, every pattern filling its beat (common.domain_figure_rhythm)."""
from fractions import Fraction
from pathlib import Path

from common.artefact_gates import exact_keys, unique_yaml
from common.constants import VALID_DURATIONS
from common.domain_figure_rhythm import FigureRhythmGrammar, FigureRhythmTreatment

_DIR: Path = Path(__file__).resolve().parents[2] / "data" / "grammars" / "device_schedule" / "figure_rhythms"
_SCHEMA: str = "figure_rhythm"
_TOP_KEYS = frozenset({"schema", "name", "min_section_bars", "opening", "treatments"})
_CACHE: dict[str, FigureRhythmGrammar] = {}


def load_figure_rhythm(*, name: str) -> FigureRhythmGrammar:
    """The grammar `<name>.yaml`, validated; loaded once per name."""
    if name not in _CACHE:
        _CACHE[name] = _load(name=name)
    return _CACHE[name]


def _load(*, name: str) -> FigureRhythmGrammar:
    assert name and "/" not in name and "\\" not in name and name not in (".", ".."), (
        f"figure_rhythm name {name!r} must be ONE file name under {_DIR}: `/`, a backslash, `.` and `..` are refused")
    path = _DIR / f"{name}.yaml"
    assert path.is_file(), f"figure_rhythm {name!r}: no file {path}; the genre key names a file in {_DIR}"
    src = str(path)
    raw = exact_keys(raw=unique_yaml(text=path.read_text(encoding="utf-8"), source=src), keys=_TOP_KEYS, source=src)
    assert raw["schema"] == _SCHEMA and raw["name"] == name, (
        f"{src}: schema {raw['schema']!r} / name {raw['name']!r} must be {_SCHEMA!r} / {name!r}")
    assert isinstance(raw["min_section_bars"], int), f"{src}: min_section_bars must be an integer"
    treatments = raw["treatments"]
    assert isinstance(treatments, dict) and treatments, f"{src}: treatments must be a non-empty mapping"
    return FigureRhythmGrammar(
        name=name, min_section_bars=raw["min_section_bars"], opening=str(raw["opening"]),
        treatments=tuple(_treatment(name=str(k), raw=v, source=f"{src} treatment {k}") for k, v in treatments.items()))


def _treatment(*, name: str, raw: object, source: str) -> FigureRhythmTreatment:
    body = exact_keys(raw=raw, keys=frozenset({"weight"}), optional=frozenset({"beats"}), source=source)
    assert isinstance(body["weight"], int), f"{source}: weight must be an integer"
    if "beats" not in body:
        return FigureRhythmTreatment(name=name, weight=body["weight"], beats=None)
    beats = body["beats"]
    assert isinstance(beats, dict) and beats, f"{source}: beats must be a non-empty mapping of beat -> values"
    return FigureRhythmTreatment(name=name, weight=body["weight"], beats={
        _value(raw=b, source=source, check=False): tuple(_value(raw=v, source=source) for v in _list(vals, source))
        for b, vals in beats.items()})


def _list(raw: object, source: str) -> list:
    assert isinstance(raw, list) and raw, f"{source}: a beat pattern must be a non-empty list, got {raw!r}"
    return raw


def _value(*, raw: object, source: str, check: bool = True) -> Fraction:
    assert isinstance(raw, str), f"{source}: note value {raw!r} must be written as a fraction string like '1/16'"
    value = Fraction(raw)
    assert value > 0 and (not check or value in VALID_DURATIONS), (
        f"{source}: note value {raw} is not in the duration vocabulary {sorted(str(d) for d in VALID_DURATIONS)}")
    return value
