"""Enumerate exact timed walks and cadential recipes."""
from fractions import Fraction as F
from typing import Iterator, Mapping

from .loader import weighted
from .tree_budget import Budget
from .tree_values import exact, ranked, require
from .tree_tonality import DEGREES, OCTAVE, Key, Slot, area, pitches
from .tree_frame import Frame

def walk(frame: Frame, args: Mapping, home: Key, seed: int, budget: Budget) -> Iterator[tuple[Slot, ...]]:
    rules = args["rules"]
    require(rules["kind"] == "harmonic_rules", frame.address, "walk needs harmonic_rules")
    route = (args["from"], *args["via"], args["to"])
    route = tuple(value for index, value in enumerate(route) if index == 0 or area(home, value) != area(home, route[index - 1]))
    if any(not any(edge["from"] == first and edge["to"] == second for edge in rules["key_edges"])
           for first, second in zip(route, route[1:])):
        return
    lengths = weighted(rules["slot_lengths"], frame.address, budget.limits["max_domain"])
    if args["entry"] not in rules["entrances"] or args["exit"] not in rules["exits"]:
        return

    def search(at: F, key_index: int, numeral: str, prior: tuple[Slot, ...]) -> Iterator[tuple[Slot, ...]]:
        budget.spend(frame.address, state=True)
        for value in ranked(seed, frame.address, f"slot_length/{len(prior)}", lengths):
            end = budget.time(at + exact(value), frame.address)
            if end > frame.end:
                continue
            slot = Slot(at, end, area(home, route[key_index]), numeral)
            path = (*prior, slot)
            if end == frame.end:
                if key_index == len(route) - 1 and numeral == args["exit"]:
                    yield path
                continue
            options = [( (key_index, target), weight) for target, weight in
                       weighted(rules["transitions"][numeral], frame.address, budget.limits["max_domain"])] if numeral in rules["transitions"] else []
            if key_index + 1 < len(route):
                before, after = route[key_index:key_index + 2]
                edges = [row["weight"] for row in rules["key_edges"] if row["from"] == before and row["to"] == after]
                options.extend(((key_index + 1, pivot["entry"]), weight) for weight in edges
                               for pivot in rules["pivots"] if (pivot["from"], pivot["to"], pivot["exit"]) == (before, after, numeral))
            for next_index, next_numeral in ranked(seed, frame.address, f"chord/{len(path)}", options):
                yield from search(end, next_index, next_numeral, path)

    yield from search(frame.start, 0, args["entry"], ())


def cadence_paths(frame: Frame, args: Mapping, home: Key, seed: int, budget: Budget) -> Iterator[tuple]:
    rules = args["rules"]
    require(rules["kind"] == "cadence_rules", frame.address, "cadence needs cadence_rules")
    target = area(home, args["target"])
    tail = args["tail_harmony"]
    if not tail or tail[-1].end != frame.start or tail[-1].key != target:
        return
    preparation = rules.get("preparation", ())
    if preparation and tuple(slot.numeral for slot in tail[-len(preparation):]) != preparation:
        return
    for recipe in ranked(seed, frame.address, "lead_in", weighted(rules["lead_in"], frame.address, budget.limits["max_domain"])):
        at = frame.start
        slots = []
        for chord in recipe:
            end = budget.time(at + exact(chord["duration"]), frame.address)
            slots.append(Slot(at, end, target, chord["chord"]))
            at = end
        if len(slots) < 2 or at != frame.end or slots[-1].numeral != rules["arrival"]["chord"]:
            continue
        for length in ranked(seed, frame.address, "tail", weighted(rules["tail"], frame.address, budget.limits["max_domain"])):
            duration = exact(length)
            if 0 < duration <= slots[-1].end - slots[-1].start:
                yield tuple(slots), duration


def cadence_options(slot: Slot, motion: Mapping, goal: str, band: tuple[int, int]) -> tuple[int, ...]:
    degree = motion[goal]
    natural = slot.key.pitch(degree)
    leading = degree == len(DEGREES) and slot.key.mode == "minor" and slot.numeral.startswith("V")
    pc = natural + leading
    return pitches(pc, band) if pc % OCTAVE in slot.chord() else ()
