"""Data contract between the organ opening and the first events of its body."""

from dataclasses import dataclass
from functools import cache
from enum import Enum
from pathlib import Path

from common.artefact_gates import exact_keys, unique_yaml
from common.constants import DIATONIC_DEGREE_COUNT
from composition_model.manual_entry_operation import EntryOperation
from rng import RngSource

_PATH = Path(__file__).resolve().parents[2] / "data" / "grammars" / "organ_opening_handoffs.yaml"


class PartRole(str, Enum):
    UPPER = "upper"
    INNER = "inner"
    LOWER = "lower"
    PEDAL = "pedal"


class Continuation(str, Enum):
    SOLO = "solo"
    PEDAL_SWEEP = "pedal_sweep"
    TONIC_PEDAL = "tonic_pedal"
    ARPEGGIATION = "arpeggiation"
    DISSONANT_ATTACK = "dissonant_attack"
    RHETORICAL_PAUSE = "rhetorical_pause"
    CHORDAL_PROCLAMATION = "chordal_proclamation"
    REPEATED_NOTE = "repeated_note"
    TRILL = "trill"
    FRAGMENTED_GESTURES = "fragmented_gestures"
    CHROMATIC_DESCENT = "chromatic_descent"
    RECITATIVE = "recitative"
    ABRUPT_ENTRY = "abrupt_entry"
    REGISTER_OPPOSITION = "register_opposition"
    OCTAVE_EXCHANGE = "octave_exchange"


@dataclass(frozen=True)
class BodyEntry:
    operation: EntryOperation
    degree: int | None
    lead: PartRole
    companions: tuple[PartRole, ...]
    material: str = "subject"


@dataclass(frozen=True)
class OpeningArrival:
    name: str
    continuation: Continuation
    arrival_degree: int | None
    carry_upper: bool
    body: tuple[BodyEntry, ...]


def describe_handoff(arrival: OpeningArrival) -> str:
    events = "; ".join(
        f"{event.operation.value} on degree {event.degree or 'drawn'}, lead {event.lead.value}, "
        f"companions {', '.join(role.value for role in event.companions) or 'none'}"
        for event in arrival.body)
    return (f"{arrival.name}, continuation {arrival.continuation.value}, "
            f"arrival degree {arrival.arrival_degree or 'drawn'}, release {'except upper' if arrival.carry_upper else 'all'}; {events or 'ordinary body'}")

def _degree(value: object, source: str) -> int | None:
    assert value is None or (type(value) is int and 1 <= value <= DIATONIC_DEGREE_COUNT), (
        f"{source}: expected null or a diatonic scale degree, got {value!r}")
    return value


def parse_body_entry(raw: object, source: str) -> BodyEntry:
    data = exact_keys(raw=raw, keys=frozenset({"operation", "degree", "lead", "companions"}),
                      optional=frozenset({"material"}), source=source)
    assert data["operation"] in tuple(EntryOperation), f"{source}: unknown operation {data['operation']!r}"
    assert data["lead"] in tuple(PartRole), f"{source}: unknown lead {data['lead']!r}"
    companions = data["companions"]
    assert isinstance(companions, list) and all(role in tuple(PartRole) for role in companions), (
        f"{source}: companions must be a list of part roles")
    assert data["lead"] not in companions and len(companions) == len(set(companions)), (
        f"{source}: companions must be distinct and exclude the lead")
    material = data.get("material", "subject")
    assert material in ("subject", "countersubject"), f"{source}: unknown thematic material {material!r}"
    return BodyEntry(operation=EntryOperation(data["operation"]), degree=_degree(data["degree"], source),
                     lead=PartRole(data["lead"]), companions=tuple(PartRole(role) for role in companions),
                     material=material)


def _arrival(name: str, raw: object) -> OpeningArrival:
    source = f"{_PATH.name} handoff {name!r}"
    data = exact_keys(raw=raw, keys=frozenset({"continuation", "arrival_degree", "release", "body"}), source=source)
    assert data["continuation"] in tuple(Continuation), f"{source}: invalid continuation {data['continuation']!r}"
    assert data["release"] in ("all", "carry_upper") and isinstance(data["body"], list), (
        f"{source}: the opening must name a supported release policy and a list of body events")
    body = tuple(parse_body_entry(entry, f"{source} body[{i}]") for i, entry in enumerate(data["body"]))
    carry_upper = data["release"] == "carry_upper"
    assert carry_upper == bool(body and body[0].operation is EntryOperation.RESOLVE_SUSPENSION), (
        f"{source}: an upper carry requires a suspension resolution as the first body event")
    return OpeningArrival(name=name, continuation=Continuation(data["continuation"]),
                          arrival_degree=_degree(data["arrival_degree"], source), carry_upper=carry_upper, body=body)

@cache
def handoff_grammar() -> dict[str, object]:
    return exact_keys(raw=unique_yaml(text=_PATH.read_text(encoding="utf-8"), source=str(_PATH)),
                      keys=frozenset({"default", "options", "handoffs", "lead_phrases", "development", "development_areas", "sequence", "runner", "excursion"}), source=str(_PATH))


def draw_handoff(*, idiom: str | None, rng: RngSource) -> OpeningArrival:
    data = handoff_grammar()
    options, raw = data["options"], data["handoffs"]
    assert isinstance(options, dict) and isinstance(raw, dict), f"{_PATH}: expected maps for options and handoffs"
    assert all(isinstance(name, str) and name for name in raw), f"{_PATH}: handoffs need names"
    rules = {name: _arrival(name, value) for name, value in raw.items()}
    default = data["default"]
    assert isinstance(default, str) and default in rules, f"{_PATH}: unknown default handoff {default!r}"
    assert all(isinstance(names, list) and names and all(isinstance(name, str) and name in rules for name in names)
               for names in options.values()), f"{_PATH}: every option must name defined handoffs"
    names = options.get(idiom, (default,))
    name = names[0] if len(names) == 1 else rng.choice(names)
    return rules[name]
