"""The `rotation` lead law over an imitative Form's rotating entries (T1b.2: output/nvoice_parts/t1/design.md S13, S15;
docs/Tier3_Design/nvoice_parts.md S4.2).

WHEN: only at an event the Form already makes -- here the rotating (development and peroration) entries, whose bars
the development plan fixes before any lead is chosen (the lead changes an entry's seat, never its bar), so the law
runs before `plan_entries` and hands it one lead per rotating entry.
WHO: the eligible part whose last turn ended longest ago (a part that never led has waited longest); ties by one
per-piece permutation drawn FIRST on the Form's own seeded lead stream (`SEED_FORM_LEAD_SALT`, which only the
seed-varied strategies read), never a per-bar coin.
HOW LONG: each turn then draws its wanted length from the formation's TENURE bound on the same stream; the law SKIPS an
event (the lead stays) while the current turn is shorter than that -- counted in SINGLE-OWNER bars, a co-run panel's
bars counting for no part (`co_run`, KB3.2b; the guarantee counts them so), while the two-bar floor stays duration -- and a turn RUNS ON past it when no eligible
other part can take the event. The exposition's leads are given (the formation's lead cycle); an exposition entry
that follows its predecessor by less than `ANSWER_GAP_BARS` is an ANSWER inside the first turn, not a turn of its
own. So no planned turn is shorter than `MIN_TURN_BARS` (the tenure floor and the answer gap make it so by
construction); only the last turn before the close may be, and the caller traces it.

`seatable(part, event_index)` is the caller's: the law is layer-free and judges no notes. Where the CURRENT lead is
not seatable at an event it hands over there even before its tenure (S4.2's rung 2, a shorter rival; KB3.2: the spun
Form's foundation cannot lead a pedal), and the law REFUSES (L030) where no other part is seatable or that turn would
fall under `MIN_TURN_BARS`. A caller whose every part is always seatable never meets it. KB3.2b (the spun keyboard
trio) adds two moves, each changing only a case the law would otherwise lose a part in: rung 2 for a STARVED part --
where the events left are no more than the parts no turn has fed yet (and that some remaining event could still seat),
staying would starve one for certain, so the longest-waiting such part takes the event once the current turn has its
two bars and its owner is fed (`_starved_takers`, `_choose`) -- and a look-ahead: a part the NEXT event, under two bars
away, could not seat is never handed this one. Both run INSIDE the law, deviating from S4.2's ladder (a rung changes
the law's input and re-plans): the forced hand-over above set that precedent. So is `fixed`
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
                   fixed: Mapping[int, int], co_run: tuple[int, int] | None,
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
        held = _held(start=start, end=bar, co_run=co_run)
        # Never hand an event to a part the NEXT event, under MIN_TURN_BARS away, would force off: a one-bar turn,
        # refused below or forbidden by S4.2 (KB3.2b, seed 12's pedal).
        soon: bool = i + 1 < len(events) and events[i + 1] - bar < MIN_TURN_BARS
        others = [p for p in eligible if p != owner and seatable(p, i) and not (soon and not seatable(p, i + 1))]
        # Rung 2 (S4.2, KB3.2): a lead that cannot continue here hands over before its tenure, a shorter rival.
        forced: bool = i not in fixed and not seatable(owner, i)
        _assert_handover(i=i, bar=bar, start=start, owner=owner, others=others, fixed=fixed, seatable=seatable,
                         forced=forced)
        fed = _fed(turns=turns, co_run=co_run)
        owed = _starved_takers(fed=fed | {owner}, eligible=eligible, others=others, events=events, i=i,
                               seatable=seatable, fixed=fixed)
        lead: int = fixed[i] if i in fixed else _choose(
            owner=owner, others=others, owed=owed, forced=forced, tenure_met=held >= wanted,
            starve_ok=bar - start >= MIN_TURN_BARS and (held >= MIN_TURN_BARS or owner in fed),
            rank=lambda p: (ended.get(p, -1), ties.index(p)))
        order.append(lead)
        if lead == owner:
            continue
        if held >= MIN_TURN_BARS or held == bar - start:   # a turn the PANEL ate gave no turn: keep its place (MINOR 3)
            ended[owner] = bar
        turns.append((bar, lead))
        wanted = rng.randint(lo, hi)
    return tuple(order), turns


def _assert_handover(*, i: int, bar: int, start: int, owner: int, others: Sequence[int], fixed: Mapping[int, int],
                     seatable: Callable[[int, int], bool], forced: bool) -> None:
    """Refuse (L030) a fixed lead that cannot lead its event, and a forced hand-over nobody can take or that would
    leave the outgoing turn under `MIN_TURN_BARS`."""
    assert i not in fixed or seatable(fixed[i], i), (
        f"the lead fixed at the event at bar {bar} is part {fixed[i]}, which cannot lead there: a fixed lead "
        f"and a part's constraint disagree upstream (L030)")
    why: str = ("none seatable, or each the next event would force off" if not others
                else f"its turn from bar {start} would be under {MIN_TURN_BARS} bars")
    assert not forced or (others and bar - start >= MIN_TURN_BARS), (
        f"part {owner} leads into the event at bar {bar}, where it cannot lead, and no other part can take it "
        f"over ({why}): the Form's events and the parts' constraints leave no rotation (L030) -- never a forced lead")


def _choose(*, owner: int, others: Sequence[int], owed: Sequence[int], forced: bool, tenure_met: bool,
            starve_ok: bool, rank: Callable[[int], tuple[int, int]]) -> int:
    """One event's lead: a STARVED part first where rung 2 may hand over (*starve_ok*: the turn has its two bars and
    its owner is fed), else the longest-waiting seatable part where the turn must or may end, else the owner."""
    if owed and starve_ok and not forced:
        return min(owed, key=rank)
    if (forced or tenure_met) and others:
        return min(others, key=rank)
    return owner


def _fed(*, turns: Sequence[Turn], co_run: tuple[int, int] | None) -> set[int]:
    """The parts a COMPLETED turn fed: one whose longest single-owner run reached `MIN_TURN_BARS` (the guarantee's
    count, `spun_rotation_owner._assert_turns`)."""
    completed = zip(turns, [start for start, _part in turns[1:]])
    return {part for (start, part), end in completed if _held(start=start, end=end, co_run=co_run) >= MIN_TURN_BARS}


def _starved_takers(*, fed: set[int], eligible: Sequence[int], others: Sequence[int], events: Sequence[int], i: int,
                    seatable: Callable[[int, int], bool], fixed: Mapping[int, int]) -> list[int]:
    """S4.2's rung 2 for a STARVED part (KB3.2b): the parts no turn has fed yet (*fed* includes the current owner, who
    may yet fill its turn) that may take event *i* now -- only where staying would make a starved part CERTAIN. A part
    counts as owed only if some remaining event could still give it a turn (fixed to it, or open and seatable for it),
    and the events left are those not fixed to a part outside the owed; where they are no more than the owed parts, at
    most one fewer can be reached. Seatable takers only (`others`); empty everywhere else, so the law is unchanged
    wherever it would reach every part."""
    left = range(i, len(events))
    owed = [p for p in eligible if p not in fed and any(
        fixed.get(j) == p or (j not in fixed and seatable(p, j)) for j in left)]
    events_left = sum(1 for j in left if j not in fixed or fixed[j] in owed)
    return [p for p in owed if p in others] if owed and events_left <= len(owed) else []


def _held(*, start: int, end: int, co_run: tuple[int, int] | None) -> int:
    """A turn's longest SINGLE-OWNER run from *start* to *end* (exclusive): the whole turn where it misses the co-run
    panel, else the longer of its runs before and after the panel -- the guarantee breaks a run at a co-run bar, which
    counts for no part (`spun_rotation_owner._assert_turns`; KB3.2 MINOR 3)."""
    if co_run is None or end <= co_run[0] or start >= co_run[0] + co_run[1]:
        return end - start
    return max(max(0, co_run[0] - start), max(0, end - (co_run[0] + co_run[1])))
