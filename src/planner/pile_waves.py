"""THE PILE'S WAVES: the far-point pile laid out in TIME, not only in bars (operator rulings
2026-09-28).

A pile cell's follower opens its certified delay in and still owes the whole subject, so where the
subject fills its claim the next cell is entered that whole delay LATE (#0526's slide) and the
drift is the running sum of the pile's delays. The layout counted the pile in ENTRIES alone, so a
subject certifying many strettos drifted past what its bars hold: duetto D/37 --subject
prize_C_42_09 piled six (7/16, 1/4, 1/2, 3/8, 7/16, 1/2), its bar-23 stretto sounded two bars late
into bar 26's arrival, and the episode after the pile had -1/2 of room.

Three rulings answer it. The pile BREAKS INTO BURSTS: a wave closes before any cell that would hand
on a whole claim or more, and the next wave opens after an episode of its own, unslid. The pile is
CAPPED at Bach's interior size and the surplus travels to other keys (`exhibition_ledger`, which
caps the station this module folds). And every span after a delayed entry WAITS FOR THE BEAT: a
delayed entry hands on its overhang rounded up to the beat, its leader holding cs1's last note over
the difference (`entry_handoff`, `EntrySpec.carry`) -- ruled for entries, and extended to the
episodes after them when blind Bob heard an exchange panel entered at beat 2 3/4 "lose the pulse". Every stretto stays whole and every
combination is still placed exactly once, in the order the ledger hands them out
(`ExhibitionLedger.next_for`); only where they sound moves. D/37's capped pile [arrival, 7/16,
1/4, 1/2] is two waves: the 7/16 hands on 1/2 (carrying a sixteenth), the 1/4 opens on beat 3 and
hands on 3/4, and the 1/2 would owe 5/4, so it opens the second wave after a link.

The overhang is `stretto_tail.entry_overhang` and the hand-off `entry_handoff`, the builder's own
statements, so the layout and the entries it seats cannot disagree (A007); `entry_planner_spans`
asserts the same bound on every entry it builds. A pile whose running overhang never reaches a
claim is ONE wave -- the common case by far -- and lays out exactly as before this module existed.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import ExhibitionLedger, GeneratedSubjectPair
from counterpoint.stretto_tail import entry_overhang
from theory.metre import beat_ceiling

_PILE_STATION: str = "far_point_pile"


def within_claim(*, overhang: Fraction, entry_bars: int, bar_length: Fraction) -> bool:
    """ONE CLAIM: whether an entry's overhang stays inside the first claim of the span it is handed
    to, so that span still opens within its own bars. The one statement of the bound -- the waves
    are cut by it and every built development entry is asserted against it
    (`entry_planner_spans._append_development_entries`), so the two cannot disagree (A007)."""
    return overhang < entry_bars * bar_length


def handed_overhang(
    *, exact: Fraction, delay: Fraction | None, metre: tuple[int, int],
) -> Fraction:
    """What an entry hands the span after it (rulings 2026-09-28): a delayed entry's overhang
    rounded up to the beat, so the next span -- an entry, or an episode -- opens on one, the
    leader holding cs1's last note over the difference. An undelayed entry has no countersubject
    tail to carry and hands its exact overhang -- on the beat whenever the slide it was given is and
    its subject fills whole beats, which `entry_planner_spans` asserts."""
    return exact if delay is None else beat_ceiling(offset=exact, metre=metre)


def entry_handoff(
    *, pair: GeneratedSubjectPair, delay: Fraction | None, entry_bars: int,
    start_offset: Fraction, may_overhang: bool,
) -> tuple[Fraction, Fraction]:
    """(overhang, carry) of one built entry: nothing where the schedule grants no overhang, else
    the handed overhang, of which `carry` is the part the leader alone sounds, holding cs1's last
    note after its follower has finished."""
    if not may_overhang:
        return Fraction(0), Fraction(0)
    exact: Fraction = entry_overhang(
        pair=pair, delay=delay, entry_bars=entry_bars,
        bar_length=Fraction(pair.metre[0], pair.metre[1]), start_offset=start_offset)
    handed: Fraction = handed_overhang(exact=exact, delay=delay, metre=pair.metre)
    return handed, handed - exact


def pile_waves(
    *, ledger: ExhibitionLedger, pair: GeneratedSubjectPair, entry_bars: int, woven: bool = False,
) -> tuple[int, ...]:
    """The entries of each wave of the pile the ledger owes, in the order they are built.

    The first wave opens on the far point's arrival statement, which is undelayed (a statement, or
    the first arrival's inversion -- `DevelopmentPlan.station_for`), so the waves always sum to
    `ledger.pile_floor()`. A ledger owing no pile is `(1,)`: the arrival alone, one wave. A cell
    stays in its wave only while the overhang it HANDS ON -- rounded up to the beat -- stays inside
    a claim: the next pile cell is slid by exactly that, the link after a wave is entered at it, and
    the corpus surplus that joins the last wave (`sized_waves`) waits for it. A woven stretto
    starts on its own downbeat with all parts, so another stretto can follow in the same wave
    only when the preceding follower has already finished."""
    bar_length: Fraction = Fraction(pair.metre[0], pair.metre[1])
    waves: list[int] = []
    size: int = 1
    slide: Fraction = Fraction(0)
    for combination in ledger.combinations:
        if combination.station != _PILE_STATION:
            continue
        handed: Fraction = _handed_from(
            pair=pair, delay=combination.offset, entry_bars=entry_bars, slide=slide)
        if (woven and slide > 0) or not within_claim(overhang=handed, entry_bars=entry_bars, bar_length=bar_length):
            waves.append(size)
            size, handed = 0, _handed_from(
                pair=pair, delay=combination.offset, entry_bars=entry_bars, slide=Fraction(0))
        assert within_claim(overhang=handed, entry_bars=entry_bars, bar_length=bar_length), (
            f"the {combination.kind} at {combination.offset} hands on {handed} ALONE, a whole "
            f"{entry_bars}-bar claim: it cannot open a wave, since the span after it would still "
            f"open a claim late. The stretto certifier's overlap floor keeps a certified delay "
            f"at most half the subject, so this row's certification is wrong -- re-certify it")
        size += 1
        slide = handed
    waves.append(size)
    assert sum(waves) == ledger.pile_floor(), (
        f"waves {waves} seat {sum(waves)} entries against the ledger's pile floor of "
        f"{ledger.pile_floor()}: the fold must walk exactly the combinations `next_for` hands the "
        f"pile")
    return tuple(waves)


def _handed_from(
    *, pair: GeneratedSubjectPair, delay: Fraction | None, entry_bars: int, slide: Fraction,
) -> Fraction:
    """What a pile cell entered *slide* late hands on (`entry_handoff`'s own statement)."""
    return entry_handoff(pair=pair, delay=delay, entry_bars=entry_bars, start_offset=slide,
                         may_overhang=True)[0]


def sized_waves(*, waves: tuple[int, ...], pile_size: int) -> tuple[int, ...]:
    """The waves of a pile of *pile_size* entries; `()` when no pile is placed.

    The corpus surplus `draw_pile_size` adds above the ledger's floor owes no combination, so its
    entries are plain statements, undelayed: they JOIN THE LAST WAVE and carry its hand-off on
    unchanged (less any slack a subject shorter than its claim leaves), never reaching a claim."""
    if pile_size == 0:
        return ()
    assert waves and pile_size >= sum(waves), (
        f"a pile of {pile_size} under the {sum(waves)} entries its waves {waves} owe: "
        f"`pile_size_for` holds the draw at or above the ledger's floor")
    return (*waves[:-1], waves[-1] + pile_size - sum(waves))
