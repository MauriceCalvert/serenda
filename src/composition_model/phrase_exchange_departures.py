"""The DEPARTURE operations of the phrase-exchange Form (`docs/Tier3_Design/intrada/_readme.md` S5): each takes the
planned phrases and either places its departure on a phrase that can take it (and no other departure took) or says
it has nowhere to go. Registry dispatch by the slice's departure name (A001); every parameter is the slice's."""
from __future__ import annotations

from dataclasses import replace
from random import Random
from typing import Callable

from composition_model.phrase_exchange_plan import PlannedPhrase, mode_of, phrase
from composition_model.phrase_exchange_records import Departure, ExchangeRules
from planner.key_planner import key_above

Phrases = list[PlannedPhrase]
Op = Callable[[ExchangeRules, Departure, Phrases, str, Random], Phrases | None]


def _free(phrases: Phrases, test: Callable[[int, PlannedPhrase], bool]) -> list[int]:
    return [i for i, p in enumerate(phrases) if not p.marked and test(i, p)]


def _bass_call(rules: ExchangeRules, dep: Departure, phrases: Phrases, home: str, rng: Random) -> Phrases | None:
    spots = _free(phrases, lambda i, p: 0 < i < len(phrases) - 1 and p.kind.name in rules.calls)
    if not spots:
        return None
    i = rng.choice(spots)
    p = phrases[i]
    new = phrase(rules=rules, kind=rules.kinds[str(dep.params["kind"])], strain=p.strain, key=p.key, rng=rng, source=p)
    return [*phrases[:i], replace(new, marked=dep.name), *phrases[i + 1:]]


def _echo(rules: ExchangeRules, dep: Departure, phrases: Phrases, home: str, rng: Random) -> Phrases | None:
    kind = rules.kinds[str(dep.params["kind"])]
    tail = len(kind.rows)
    spots = _free(phrases, lambda i, p: i < len(phrases) - 1 and p.kind.name in dep.params["after"] and all(p.cells[-tail:])
                  and rules.cells[p.cells[-tail]].steps[0] is not None)
    if not spots:
        return None
    i = rng.choice(spots)
    p = replace(phrases[i], marked=dep.name)
    echo = phrase(rules=rules, kind=kind, strain=p.strain, key=p.key, rng=rng, source=p)
    return [*phrases[:i], p, replace(echo, marked=dep.name), *phrases[i + 1:]]


def _deceptive(rules: ExchangeRules, dep: Departure, phrases: Phrases, home: str, rng: Random) -> Phrases | None:
    spots = _free(phrases, lambda i, p: p.kind.name in dep.params["kinds"] and p.degrees[-2:] == (1, 1))
    if not spots:
        return None
    i = rng.choice(spots)
    p = phrases[i]
    turned = replace(p, degrees=(*p.degrees[:-2], *([int(dep.params["arrival"])] * 2)), marked=dep.name)
    again = phrase(rules=rules, kind=rules.kinds[str(dep.params["extension"])], strain=p.strain, key=p.key, rng=rng)
    return [*phrases[:i], turned, replace(again, marked=dep.name), *phrases[i + 1:]]


def _pause(rules: ExchangeRules, dep: Departure, phrases: Phrases, home: str, rng: Random) -> Phrases | None:
    spots = _free(phrases, lambda i, p: i + 1 < len(phrases) and phrases[i + 1].kind.name in dep.params["before"])
    if not spots:
        return None
    i = rng.choice(spots)
    return [*phrases[:i], replace(phrases[i], rest_after=int(dep.params["rest_units"]), marked=dep.name),
            *phrases[i + 1:]]


def _key_shift(rules: ExchangeRules, dep: Departure, phrases: Phrases, home: str, rng: Random) -> Phrases | None:
    spots = _free(phrases, lambda i, p: p.kind.name in dep.params["kinds"] and p.key == home and 0 < i
                  and phrases[i - 1].strain == p.strain and i + 1 < len(phrases) and phrases[i + 1].strain == p.strain)
    if not spots:
        return None
    i = rng.choice(spots)
    shift = rules.key_shift[mode_of(home)]
    offset = rng.choice(sorted(shift))
    key = key_above(key=home, interval=offset, minor=shift[offset] == "minor")
    return [*phrases[:i], replace(phrases[i], key=key, marked=dep.name), *phrases[i + 1:]]


def _syncopation(rules: ExchangeRules, dep: Departure, phrases: Phrases, home: str, rng: Random) -> Phrases | None:
    spots = _free(phrases, lambda i, p: p.kind.name in dep.params["kinds"] and bool(p.cells[0]))
    if not spots:
        return None
    i = rng.choice(spots)
    p = phrases[i]
    return [*phrases[:i], replace(p, cells=(str(dep.params["cell"]), *p.cells[1:]), marked=dep.name), *phrases[i + 1:]]


def _extension(rules: ExchangeRules, dep: Departure, phrases: Phrases, home: str, rng: Random) -> Phrases | None:
    spots = _free(phrases, lambda i, p: i < len(phrases) - 1 and p.kind.name == dep.params["from"])
    if not spots:
        return None
    i = rng.choice(spots)
    p = phrases[i]
    longer = phrase(rules=rules, kind=rules.kinds[str(dep.params["to"])], strain=p.strain, key=p.key, rng=rng)
    return [*phrases[:i], replace(longer, marked=dep.name), *phrases[i + 1:]]


OPERATIONS: dict[str, Op] = {"bass_call": _bass_call, "echo": _echo, "deceptive": _deceptive, "pause": _pause,
                             "key_shift": _key_shift, "syncopation": _syncopation, "extension": _extension}
