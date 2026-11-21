"""Load the organ lead phrases and development groups."""

from functools import cache
from random import Random

from composition_model.manual_handoff_rules import BodyEntry, PartRole, handoff_grammar, parse_body_entry

_PATH = "organ_opening_handoffs.yaml"
_LEAD_PHRASE_SALT = 459702
_DEVELOPMENT_SALT = 459703


def draw_lead_phrase(*, seed: int) -> tuple[str, tuple[BodyEntry, ...]]:
    raw = handoff_grammar()["lead_phrases"]
    assert isinstance(raw, dict) and raw, f"{_PATH}: lead_phrases must be a nonempty map"
    assert all(isinstance(name, str) and name and isinstance(entries, list)
               for name, entries in raw.items()), f"{_PATH}: each lead phrase needs a name and event list"
    phrases = {name: tuple(parse_body_entry(entry, f"{_PATH} lead phrase {name}") for entry in entries)
               for name, entries in raw.items()}
    for name, events in phrases.items():
        assert len(events) == 4, f"{_PATH}: {name} needs two call bars and two answer bars"
        call, link, answer, arrival = events
        assert call.lead in (PartRole.LOWER, PartRole.PEDAL) and link.lead is call.lead, (
            f"{_PATH}: {name} needs one low voice to lead both call bars")
        assert not call.companions and not link.companions and call.degree != link.degree, (
            f"{_PATH}: {name} needs an exposed call over changing harmony")
        assert answer.lead is arrival.lead is PartRole.UPPER and call.lead in answer.companions, (
            f"{_PATH}: {name} needs the low voice to support the upper answer")
        assert all(event.degree is not None for event in events), f"{_PATH}: {name} needs a root for each bar"
    name = Random(seed + _LEAD_PHRASE_SALT).choice(tuple(phrases))
    return name, phrases[name]


@cache
def _development() -> tuple[dict[str, tuple[BodyEntry, ...]], ...]:
    raw = handoff_grammar()["development"]
    assert isinstance(raw, dict) and raw, f"{_PATH}: development needs ordered phrase groups"
    groups: list[dict[str, tuple[BodyEntry, ...]]] = []
    for group, routes in raw.items():
        assert isinstance(routes, dict) and routes, f"{_PATH}: {group} needs named routes"
        assert all(isinstance(events, list) and events for events in routes.values()), (
            f"{_PATH}: {group} routes need event lists")
        plans = {name: tuple(parse_body_entry(event, f"{_PATH} development {group}/{name}") for event in events)
                 for name, events in routes.items()}
        assert len({len(events) for events in plans.values()}) == 1, (
            f"{_PATH}: {group} routes must share a phrase length")
        assert all(event.degree is not None for events in plans.values() for event in events), (
            f"{_PATH}: {group} development bars must declare harmonic roots")
        groups.append(plans)
    return tuple(groups)


def body_sequence_rules() -> object:
    return handoff_grammar()["sequence"]


def body_excursion_rules() -> object:
    return handoff_grammar()["excursion"]


def body_runner_rules() -> object:
    return handoff_grammar()["runner"]


def development_areas() -> tuple[tuple[str, int], ...]:
    raw = handoff_grammar()["development_areas"]
    groups = _development()
    assert isinstance(raw, list) and len(raw) == len(groups), f"{_PATH}: each phrase group needs a tonal area"
    assert all(area in ("home", "relative", "subdominant", "relative_subdominant", "dominant") for area in raw) and raw[-1] == "home", (
        f"{_PATH}: development areas need supported key relations and must end at home")
    return tuple((area, len(next(iter(group.values())))) for area, group in zip(raw, groups, strict=True))


def development_groups() -> tuple[str, ...]:
    _development()
    return tuple(handoff_grammar()["development"])


def development_bars() -> int:
    return sum(len(next(iter(group.values()))) for group in _development())


def draw_development(*, seed: int) -> tuple[tuple[str, tuple[BodyEntry, ...]], ...]:
    rng = Random(seed + _DEVELOPMENT_SALT)
    return tuple(rng.choice(tuple(group.items())) for group in _development())
