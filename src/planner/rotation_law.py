"""The `rotation` lead law over an imitative Form's rotating entries (T1b.2: output/nvoice_parts/t1/design.md S13, S15;
docs/Tier3_Design/nvoice_parts.md S4.2).

WHEN: only at an event the Form already makes -- here the rotating (development and peroration) entries, whose bars
the development plan fixes before any lead is chosen (the lead changes an entry's seat, never its bar), so the law
runs before `plan_entries` and hands it one lead per rotating entry.
WHO: the eligible part whose last turn ended longest ago (a part that never led has waited longest); ties by one
per-piece permutation drawn FIRST on the Form's own seeded lead stream (`SEED_FORM_LEAD_SALT`, which only the
seed-varied strategies read), never a per-bar coin.
HOW LONG: each turn then draws its wanted length from the formation's TENURE bound on the same stream; the law SKIPS an
event (the lead stays) while the current turn is shorter than that, and a turn RUNS ON past it when no eligible
other part can take the event. The exposition's leads are given (the formation's lead cycle); an exposition entry
that follows its predecessor by less than `ANSWER_GAP_BARS` is an ANSWER inside the first turn, not a turn of its
own. So no planned turn is shorter than `MIN_TURN_BARS` (the tenure floor and the answer gap make it so by
construction); only the last turn before the close may be, and the caller traces it.

`seatable(part, event_index)` is the caller's: the law is layer-free and judges no notes. Where the CURRENT lead is
not seatable at an event it hands over there even before its tenure (S4.2's rung 2, a shorter rival; KB3.2: the spun
Form's foundation cannot lead a pedal), and the law REFUSES (L030) where no other part is seatable or that turn would
fall under `MIN_TURN_BARS`. A caller whose every part is always seatable never meets it. So is `fixed`
(event index -> part): an event whose lead the REALISER fixes (the woven stretto's one geometry, T1d.2a) takes that
lead -- a turn opens there unless the part already owns it -- and the law rotates the other events around it.
"""
import random
from collections.abc import Callable, Mapping, Sequence

# An exposition entry closer than this to the one before it is an answer inside the first turn (T1 design S13 F-m2).
ANSWER_GAP_BARS: int = 2
# The shortest planned owner turn (S4.2: "a planned owner turn is never one bar long"; tenure is 2 bars or more).
MIN_TURN_BARS: int = 2

Turn = tuple[int, int]   # (start bar, owner part)


def exposition_turns(*, entries: Sequence[tuple[int, int]]) -> list[Turn]:
    """The exposition's turns from its (bar, lead) entries in bar order: a new turn only where an entry follows the
    previous one by at least `ANSWER_GAP_BARS` (else it answers inside the turn)."""
    assert entries, "an imitative exposition has at least one entry"
    turns: list[Turn] = [entries[0]]
    for (prev_bar, _prev), (bar, lead) in zip(entries, entries[1:]):
        if bar - prev_bar >= ANSWER_GAP_BARS and lead != turns[-1][1]:
            turns.append((bar, lead))
    return turns


def rotation_order(*, exposition: Sequence[tuple[int, int]], events: Sequence[int], eligible: Sequence[int],
                   seatable: Callable[[int, int], bool], tenure: tuple[int, int], rng: random.Random,
                   fixed: Mapping[int, int],
                   ) -> tuple[tuple[int, ...], list[Turn]]:
    """One lead per rotating entry at *events* (ascending bars), and the turns the law makes (module docstring)."""
    lo, hi = tenure
    assert MIN_TURN_BARS <= lo <= hi, f"a tenure bound {tenure} must lie at or above {MIN_TURN_BARS} bars"
    assert list(events) == sorted(events), f"the rotating entries' bars {list(events)} are not in bar order"
    assert all(0 <= i < len(events) and part in eligible for i, part in fixed.items()), (
        f"a fixed lead {dict(fixed)} names an event outside 0..{len(events) - 1} or a part outside {list(eligible)}")
    ties: list[int] = list(eligible)
    rng.shuffle(ties)
    turns: list[Turn] = exposition_turns(entries=exposition)
    ended: dict[int, int] = {}
    wanted: int = rng.randint(lo, hi)
    order: list[int] = []
    for i, bar in enumerate(events):
        start, owner = turns[-1]
        others = [p for p in eligible if p != owner and seatable(p, i)]
        # Rung 2 (S4.2, KB3.2): a lead that cannot continue here hands over before its tenure, a shorter rival.
        assert i not in fixed or seatable(fixed[i], i), (
            f"the lead fixed at the event at bar {bar} is part {fixed[i]}, which cannot lead there: a fixed lead "
            f"and a part's constraint disagree upstream (L030)")
        forced: bool = i not in fixed and not seatable(owner, i)
        why: str = "none seatable" if not others else f"its turn from bar {start} would be under {MIN_TURN_BARS} bars"
        assert not forced or (others and bar - start >= MIN_TURN_BARS), (
            f"part {owner} leads into the event at bar {bar}, where it cannot lead, and no other part can take it "
            f"over ({why}): the Form's events and the parts' constraints leave no rotation (L030) -- never a forced lead")
        lead: int = fixed[i] if i in fixed else (
            min(others, key=lambda p: (ended.get(p, -1), ties.index(p))) if (forced or bar - start >= wanted) and others
            else owner)
        order.append(lead)
        if lead == owner:
            continue
        ended[owner] = bar
        turns.append((bar, lead))
        wanted = rng.randint(lo, hi)
    return tuple(order), turns
