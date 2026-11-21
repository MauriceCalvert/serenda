"""Draw a relative-key itinerary and its harmonies from an authored grammar."""

from dataclasses import dataclass
from pathlib import Path
from random import Random

from common.constants import _ROOT
from common.domain import ResolvedBrief
from common.yaml_cache import read_yaml
from planner.key_planner import key_above

TEXTURES = ("sweep", "recitative", "cascade", "reply")
BODY_BARS_RANGE = (28, 45)
_GRAMMAR_DIR = _ROOT / "data" / "grammars"
_LAYOUT_SALT = 380249


@dataclass(frozen=True)
class Section:
    start_bar: int
    key: str
    texture: str
    roots: tuple[int, ...]


@dataclass(frozen=True)
class Itinerary:
    route: str
    sections: tuple[Section, ...]

    @property
    def bars(self) -> int:
        return sum(len(section.roots) for section in self.sections)

    def journey(self) -> list[tuple[int, str]]:
        return [(section.start_bar, section.key) for index, section in enumerate(self.sections)
                if not index or section.key != self.sections[index - 1].key]


def _route_table(path: Path) -> dict[str, list]:
    data = read_yaml(path)
    assert isinstance(data, dict) and set(data) == {"routes"}, f"{path}: expected a routes mapping"
    routes = data["routes"]
    assert isinstance(routes, dict) and routes, f"{path}: declare at least one route"
    assert all(isinstance(name, str) and isinstance(rows, list) and len(rows) > 1
               for name, rows in routes.items()), f"{path}: each named route needs multiple sections"
    return routes


def _section(row: object, *, bar: int, home: str, rng: Random) -> Section:
    assert isinstance(row, list) and len(row) == 3, "each itinerary section needs texture, key offset and progressions"
    texture, offset, variants = row
    assert texture in TEXTURES, f"unknown section texture {texture!r}: choose from {TEXTURES}"
    assert type(offset) is int and -11 <= offset <= 11, f"invalid semitone offset {offset!r}"
    assert isinstance(variants, list) and variants and all(
        isinstance(roots, list) and len(roots) >= 2 and all(type(d) is int and 1 <= d <= 7 for d in roots)
        for roots in variants), "each section needs alternatives of at least two legal root degrees"
    return Section(bar, home if offset == 0 else key_above(key=home, interval=offset, minor=True),
                   texture, tuple(rng.choice(variants)))


def layout(brief: ResolvedBrief) -> Itinerary:
    name = brief.plan_models
    assert name and "/" not in name and chr(92) not in name and name not in (".", ".."), (
        "the itinerary requires a plan_models grammar stem")
    routes = _route_table(_GRAMMAR_DIR / f"{name}.yaml")
    route = tuple(routes)[brief.seed % len(routes)]  # lawcheck: L028 -- seed indexes the route table
    rng = Random(brief.seed + _LAYOUT_SALT)
    bar = 1
    sections: list[Section] = []
    for row in routes[route]:
        section = _section(row, bar=bar, home=brief.home_key, rng=rng)
        sections.append(section)
        bar += len(section.roots)
    plan = Itinerary(route, tuple(sections))
    assert BODY_BARS_RANGE[0] <= plan.bars <= BODY_BARS_RANGE[1], f"{route}: unsupported body length {plan.bars}"
    assert sections[0].key == sections[-1].key == brief.home_key, f"{route}: begin and end in the home key"
    assert sections[0].roots[0] == 1 and sections[-1].roots[-1] == 5, f"{route}: open on tonic, prepare the close"
    assert all(section.roots[:2] == (5, 1) for previous, section in zip(sections, sections[1:])
               if previous.key != section.key), f"{route}: each new key needs its own dominant and tonic"
    return plan
