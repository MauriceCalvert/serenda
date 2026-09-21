"""One FREE figure window dealt out (M007/M008 companion of `solo_line_weave`).

A window that is not holding the piece's principal figure has its slots dealt: some sound the bar's
bass anchor, some sound the window's roof, and every slot left states a chord function drawn from
that slot's own measured share (S4e, `docs/Tier3_Design/cello_prelude.md` S21). This was
`solo_line_weave._slots` and its three helpers; it moved here when the repeat law below arrived and
the module reached M008's cap.

**NO SLOT SOUNDS WHAT THE SLOT BEFORE IT SOUNDED (finding #0491).** Inside a window this is a
LEGALITY, not a weight: the seat the previous slot took is struck out of the live set before the
draw, exactly as `solo_line_weave_figure.draw_figure` already strikes it out of the principal
figure's own path. It was the free windows that had no such rule, and the three ways they broke it
are each one line of this module: the bass sounding two ADJACENT slots (the same anchor twice), the
top sounding two adjacent slots (the same roof twice), and two adjacent fillers drawing the same
member -- which, since `forced_share` gives an interior member exactly one seat 0.79 to 0.99 of the
time, is the same pitch again. Nine composed seeds sounded 0.1435 repeat links per note against the
family's 0.0110, with 549 of 6709 onsets inside a run of three or more against Bach's 18 of 2283.

**The window BOUNDARY is left alone, and that is the law rather than an omission.** Bach's runs of
two are seam events -- 11 of 13 straddle a beat or a bar line -- and a figure window IS a beat
(BWV 1009) or a half bar (BWV 1007), so the only repeat this deal can write is one that straddles
the metrical seam the family puts them on. A run of three cannot form across a boundary either: the
slot after it excludes what the boundary just restated.

**A window of ONE seat is the one place the law cannot be stated.** Its roof IS its floor, so every
slot sounds the same pitch whatever is drawn, and the checker refuses the piece it writes
(`checker.piece_checker_repeat_runs`). That is D015/L030's rendered-for-diagnosis surface, not a
degraded construction: the fault is the ROOF's -- `solo_line_top` reads a zero strand gap as a
window with no register, where the corpus says BWV 1009 sounds no pitch even three times running --
and it belongs to the register work, not to this draw.
"""
from __future__ import annotations

from collections.abc import Iterable

from common.domain import ModelPlan
from common.domain_weave import WEAVE_MEMBERS, WeaveSlot
from composition_model.solo_line_draw import pick
from composition_model.solo_line_weave_seats import BASS, member
from rng import RngSource


def deal(*, plan: ModelPlan, cells: int, seats: tuple[int, ...], carries: bool, pinned: bool,
         root_offset: int, rng: RngSource) -> tuple[int, ...]:
    """One window dealt out: the bass's slots, the top's slots, and a chord function for the rest.

    Each filler is handed the seats its two NEIGHBOURS took -- a strand's, or the filler before it --
    so no slot restates either (#0491). The slots are filled in order, so the seat behind is always
    decided; the seat ahead is decided only where it is a strand, which is the one place an interior
    filler could have collided with one."""
    taken: dict[int, int] = {}
    # The clock's PIN means precisely that the bass's first strike is slot 0 (`solo_line_clock`), so an
    # unpinned carrying window strikes it anywhere BUT there. Letting slot 0 be drawn again on its own
    # share counted it twice and the bass took the downbeat 0.627 of the time against the model's 0.524,
    # which in turn squeezed the top off a slot it owns 0.238 of the time.
    for slot in _strand_slots(plan=plan, bass=True, forced=(0,) if pinned else (),
                              live=range(cells) if pinned else range(1, cells),
                              carries=carries, rng=rng):
        taken[slot] = BASS
    for slot in _strand_slots(plan=plan, bass=False, live=[s for s in range(cells) if s not in taken],
                              forced=(), carries=True, rng=rng):
        taken[slot] = len(seats) - 1
    for slot in range(cells):
        if slot not in taken:
            taken[slot] = _filler(plan=plan, seat_count=len(seats), row=plan.weave.rows[slot],
                                  root_offset=root_offset, before=taken.get(slot - 1),
                                  after=taken.get(slot + 1), forward_edge=slot + 2 == cells,
                                  rng=rng)
    return tuple(position for _slot, position in sorted(taken.items()))


def _strand_slots(*, plan: ModelPlan, bass: bool, live: Iterable[int], forced: tuple[int, ...],
                  carries: bool, rng: RngSource) -> tuple[int, ...]:
    """Which slots of this window a strand sounds: how MANY from the model's own histogram, then WHICH
    weighted by each slot's measured share of that strand -- and never two ADJACENT slots, which would
    sound one pitch twice running (#0491).

    The bass answers to the CLOCK (S3f/S3g), which is ear-approved and stays authoritative: a window the
    clock leaves clear sounds no bass at all, and one the clock pinned sounds it on slot 0 whatever else it
    takes. So the bass's count is drawn from the histogram's rows of one or more. The TOP has no clock and
    its histogram keeps its zero -- BWV 1007 writes 2 windows in 84 whose top never sounds, and a strand
    that can rest is the one property a ceiling never had (S18.5). The histogram is filtered by the room
    the no-adjacency law leaves rather than by the raw slot count, so the draw never asks for a count it
    would then have to abandon half-placed."""
    options = [s for s in live]
    if not carries or not options:
        return ()
    found = [s for s in forced if s in options]
    rows = [(float(seen), count) for count, seen in plan.weave.strikes(bass=bass)
            if (count >= 1 or not bass) and count <= _spread(options=options, found=found)]
    assert rows, (
        f"the model's strike histogram for the {'bass' if bass else 'top'} leaves a window of "
        f"{len(options)} slots no count to draw")
    wanted = pick(options=rows, rng=rng)
    while len(found) < wanted:
        share = [(_share(plan.weave.rows[s], bass=bass), s) for s in options
                 if s not in found and all(abs(s - other) > 1 for other in found)]
        live_share = [(w, s) for w, s in share if w > 0]
        if not live_share:
            break
        found.append(pick(options=live_share, rng=rng))
    return tuple(sorted(found))


def _spread(*, options: list[int], found: list[int]) -> int:
    """How many of `options` a strand could sound with no two adjacent, counting what it already holds.

    Greedy from the left, which is exact on a path: the slots are consecutive integers, so taking the
    leftmost slot still free never costs a later one."""
    taken = list(found)
    for slot in sorted(options):
        if all(abs(slot - other) > 1 for other in taken):
            taken.append(slot)
    return len(taken)


def _share(row: WeaveSlot, *, bass: bool) -> float:
    return row.bass_share if bass else row.top_share


def _filler(*, plan: ModelPlan, seat_count: int, row: WeaveSlot, root_offset: int,
            before: int | None, after: int | None, forward_edge: bool, rng: RngSource) -> int:
    """One slot that sounds neither strand: the chord function it states, then the seat that states it.

    The function is drawn over the members that HAVE a seat strictly between the two strands and clear of
    `before`, each at this slot's own measured count -- a member with nowhere to sit is not drawn rather
    than drawn and repaired, and the seat the slot before sounded is nowhere to sit (#0491)."""
    inside = range(1, seat_count - 1)
    offers = {name: [p for p in inside
                     if p != before and member(position=p, root_offset=root_offset) == name]
              for name in WEAVE_MEMBERS}
    live = [(float(row.member(name)), name) for name in WEAVE_MEMBERS
            if row.member(name) > 0 and offers[name]]
    if not live:
        return _end(row=row, seat_count=seat_count, before=before, after=after,
                    forward_edge=forward_edge, rng=rng)
    found = offers[pick(options=live, rng=rng)]
    if len(found) == 1:
        return found[0]
    return found[0] if rng.random() < plan.weave.two_seats_lower_share else found[-1]


def _end(*, row: WeaveSlot, seat_count: int, before: int | None, after: int | None,
         forward_edge: bool, rng: RngSource) -> int:
    """A slot with no interior seat left sounds one of the window's two ENDS, weighted as this slot
    sounds them.

    A window TWO seats wide has no interior seat at all, and that is not a fallback but the only
    surface it has. `free` is the ends the repeat law leaves clear of BOTH neighbours -- the forward
    one matters here and nowhere else, because this is the only draw that can reach an end a strand
    already holds.

    BOXED IN, IT RESTATES THE NEIGHBOUR WHOSE OWN OTHER SIDE IS INSIDE THIS WINDOW. Two seats with a
    strand on each side leave nothing that is neither, so the slot writes one link -- which the family
    calls ordinary (13 runs of two in 2283 onsets). Keeping that link off the window's EDGE is what
    stops it growing: a link at the last slot can chain with the boundary repeat that legitimately
    follows it and make a run of three, and one at the first slot with the one before. `forward_edge`
    says the slot ahead is the window's last, so the link goes backward instead; a window of one seat
    (no register at all -- the roof folds onto the floor) has neither, and the module docstring hands
    that piece to the checker rather than repairing it here."""
    ends = (BASS, seat_count - 1)
    free = [s for s in ends if s != before and s != after]
    if not free:
        boxed = before if forward_edge else after
        free = [BASS if boxed is None else boxed]
    weighted = [(w, s) for w, s in ((row.bass_share, BASS), (row.top_share, seat_count - 1))
                if w > 0 and s in free]
    return pick(options=weighted or [(1.0, free[-1])], rng=rng)
