"""The whole PLAN of a phrase-exchange piece (`docs/Tier3_Design/intrada/_readme.md` S5-S6): the phrases, then the
seed's departures -- one `counts` alternative, that many of each strength, each placed where it can go -- then the
plausibility check. Pure: the same rules, seed and key give the same plan (A005)."""
from __future__ import annotations

from functools import lru_cache
from typing import Callable

from composition_model.phrase_exchange_departures import OPERATIONS
from composition_model.phrase_exchange_expansion import align_phrase, expand_phrases
from composition_model.phrase_exchange_plan import (ExchangePlan, PlannedDeparture, PlannedPhrase, check_plausible,
                                                    draw_phrases)
from composition_model.phrase_exchange_records import STRENGTHS, ExchangeRules
from composition_model.phrase_exchange_rules import load_exchange_rules


def _bars(phrases: list[PlannedPhrase], name: str, window_bars: int) -> str:
    spans, bar = [], 1
    for p in phrases:
        if p.marked == name:
            spans.append((bar, bar + p.windows // window_bars - 1))
        bar += p.windows // window_bars
    return f"at the end of bar {spans[-1][1]}" if name == "pause" else f"bars {spans[0][0]}-{spans[-1][1]}"


# What each departure did, read off the phrases it marked (the first, and the one after the last).
_WHAT: dict[str, Callable[[PlannedPhrase, PlannedPhrase | None], str]] = {
    "bass_call": lambda p, _: "the foundation states the call alone under held upper parts",
    "echo": lambda p, _: f"the {p.kind.name}'s last two bars echoed by the middle part alone over the foundation",
    "deceptive": lambda p, _: "the close turns V -> VI and is made again",
    "pause": lambda p, n: f"every part breaks off {p.rest_after} sixteenths before the {n.kind.name if n else 'end'}",
    "key_shift": lambda p, _: f"the {p.kind.name} moves to {p.key}",
    "syncopation": lambda p, _: f"the {p.kind.name}'s first beat set off the beat (quaver, crotchet, quaver)",
    "extension": lambda p, _: "a three-bar reply",
}


def _what(name: str, phrases: list[PlannedPhrase]) -> str:
    marks = [i for i, p in enumerate(phrases) if p.marked == name]
    after = phrases[marks[-1] + 1] if marks[-1] + 1 < len(phrases) else None
    return _WHAT[name](phrases[marks[0]], after)


def plan_piece(*, rules: ExchangeRules, seed: int, home: str, window_bars: int,
               target_bars: int | None = None) -> ExchangePlan:
    assert set(rules.departures) <= set(OPERATIONS) & set(_WHAT), (
        f"{rules.slice}: departures {sorted(set(rules.departures) - set(OPERATIONS))} have no operation; "
        f"the built ones are {sorted(OPERATIONS)}")
    index, phrases, rng = draw_phrases(rules=rules, seed=seed, home=home)
    count = rng.choice(rules.counts)
    taken: list[str] = []
    for strength in STRENGTHS:
        names = sorted(n for n, d in rules.departures.items() if d.strength == strength)
        order = rng.sample(names, len(names))
        for _ in range(count.get(strength, 0)):
            placed = next(((n, out) for n in order if n not in taken
                           for out in [OPERATIONS[n](rules, rules.departures[n], phrases, home, rng)] if out), None)
            assert placed is not None, f"{rules.slice} seed {seed}: no {strength} departure has room; widen the slice"
            taken.append(placed[0])
            phrases = placed[1]
    phrases = [align_phrase(p, window_bars) for p in phrases]
    if target_bars is not None and rules.expansion:
        phrases = expand_phrases(rules=rules, phrases=phrases, target_bars=target_bars,
                                 windows_per_bar=window_bars, rng=rng)
    check_plausible(rules=rules, phrases=tuple(phrases), home=home, window_bars=window_bars,
                    target_bars=target_bars if rules.expansion else None)
    departures = tuple(PlannedDeparture(name=n, strength=rules.departures[n].strength,
                                        phrase=next(i for i, p in enumerate(phrases) if p.marked == n),
                                        what=f"{_what(n, phrases)}, {_bars(phrases, n, window_bars)}") for n in taken)
    return ExchangePlan(home=home, plan_index=index, call=phrases[0].kind.name, phrases=tuple(phrases),
                        departures=departures)


@lru_cache(maxsize=32)
def cached_plan(*, slice_name: str, seed: int, home: str, window_bars: int,
                target_bars: int | None = None) -> ExchangePlan:
    """The plan, drawn once per piece: `body_bars` and `build_spans` read the same one."""
    return plan_piece(rules=load_exchange_rules(slice_name), seed=seed, home=home, window_bars=window_bars,
                      target_bars=target_bars)
