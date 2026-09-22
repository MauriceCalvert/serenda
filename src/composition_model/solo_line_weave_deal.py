"""One FREE figure window dealt out (M007/M008 companion of `solo_line_weave`).

A window that is not holding the piece's principal figure has its slots dealt: some sound the bar's
bass anchor, some sound the window's roof, and every slot left states a chord function drawn from
that slot's own measured share (S4e, `docs/Tier3_Design/cello_prelude.md` S21). This was
`solo_line_weave._slots` and its three helpers; it moved here when the repeat law below arrived and
the module reached M008's cap.

**NO SLOT SOUNDS WHAT THE SLOT BEFORE IT SOUNDED (finding #0491).** Inside a window this is a
LEGALITY, not a weight, exactly as `solo_line_weave_figure.draw_figure` already refuses the seat the
slot before took on the principal figure's own path. It was the free windows that had no such rule,
and the three ways they broke it are each one line of this module: the bass sounding two ADJACENT
slots (the same anchor twice), the top sounding two adjacent slots (the same roof twice), and two
adjacent fillers drawing the same member -- which, since `forced_share` gives an interior member
exactly one seat 0.79 to 0.99 of the time, is the same pitch again. Nine composed seeds sounded
0.1435 repeat links per note against the family's 0.0110, with 549 of 6709 onsets inside a run of
three or more against Bach's 18 of 2283.

**THE LEGALITY BINDS THE SEAT, NEVER THE DRAW THAT CHOOSES A MEMBER.** A strand's slots are chosen
under it (`_strand_slots` filters the count histogram by the room the rule leaves, so the draw never
asks for a count it would have to abandon half-placed), and a filler draws its chord function at the
mine's own count and only then takes a seat clear of the slot before (`_filler`). Conditioning the
FUNCTION on the taken seat is the one thing this module must not do: it deletes every member whose
single interior seat is that one, shares its count out among the rest, and so pays for the repeat
rule out of the chord-tone marginal that S4e pins to Bach. `_boxed` is the forced residue of that
rule, and it is the window's geometry talking rather than a standing charge -- it fires on 0.0943 of
filler draws, 0.2674 where a window has two interior seats or fewer and **0 of 199 from ten up**.

**This alone did NOT recover `check_a_slot_states_the_chord_as_often_as_the_model_does[1007-C]`**
(#0491). Drawing the function unconditioned puts `[1009-F]` back on master's own share to three
decimals, which is the check that this does what it claims; `[1007-C]` moved the other way. Kept
because a legality must not deduct from a measured marginal whatever the arithmetic does; the band is
Bach's and is never the knob. What DID recover it (2026-09-23) was the model reading the weave's
windows over ONE population: the clock's pin as the conditional it is (`solo_line_clock`), and the
roof's window gap over the no-adjacency windows. Slot 1's residue was the rule below paid in narrow
windows -- a slot after a FILLER is boxed where a slot after the pinned bass never is, and every BWV
1007 window narrower than a fourth restates a pitch inside itself, so a gap read over all windows
planned 3-seat windows whose one interior seat is a non-chord step. Slot 1 rose 0.783 -> 0.804.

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
    # which in turn squeezed the top off a slot it owns 0.238 of the time. The pin's rate is therefore
    # the clock's alone, and it is the share OF CARRYING windows that open on the anchor (#0491).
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

    THE FUNCTION IS DRAWN UNCONDITIONED, AND ONLY THEN SEATED CLEAR OF `before` (#0491). Striking the
    taken seat out before the function is drawn deletes from `live` every member whose only interior
    seat it is, and that member's measured count is then shared out among the rest -- so the
    no-adjacency legality was being paid for out of the CHORD-TONE MARGINAL, which is the one quantity
    S4e pins to Bach's own. The legality is a property of the SEAT, so it is applied to the seat: each
    member keeps the count the mine gave it, and the draw is conditioned only where the window
    genuinely forces it (`_boxed`). The module docstring records what this did and did NOT recover.

    `offers` is therefore every interior seat stating a member, exactly as it was before this law
    existed -- a member with nowhere to sit AT ALL is still not drawn, which is the window's geometry
    and not the repeat rule."""
    inside = range(1, seat_count - 1)
    offers = {name: [p for p in inside if member(position=p, root_offset=root_offset) == name]
              for name in WEAVE_MEMBERS}
    live = [(float(row.member(name)), name) for name in WEAVE_MEMBERS
            if row.member(name) > 0 and offers[name]]
    if not live:
        return _end(row=row, seat_count=seat_count, before=before, after=after,
                    forward_edge=forward_edge, rng=rng)
    found = [p for p in offers[pick(options=live, rng=rng)] if p != before]
    if not found:
        return _boxed(plan=plan, offers=offers, row=row, seat_count=seat_count, before=before,
                      after=after, forward_edge=forward_edge, rng=rng)
    return _seat(plan=plan, seats=found, rng=rng)


def _seat(*, plan: ModelPlan, seats: list[int], rng: RngSource) -> int:
    """Which of a member's seats states it: its only one, or the model's own lower/upper split."""
    if len(seats) == 1:
        return seats[0]
    return seats[0] if rng.random() < plan.weave.two_seats_lower_share else seats[-1]


def _boxed(*, plan: ModelPlan, offers: dict[str, list[int]], row: WeaveSlot, seat_count: int,
           before: int | None, after: int | None, forward_edge: bool, rng: RngSource) -> int:
    """The member drawn has exactly ONE interior seat and the slot before sounded it.

    This is the only place the repeat law reaches the member draw, and here it is a genuine forcing by
    the window rather than a standing deduction from every slot: the draw falls back to the members
    that still have a seat the law leaves, each at its own measured count, and to the window's ends
    when none of them does. A narrow window is where it fires -- the narrower the register, the fewer
    seats a member has to move to."""
    live = [(float(row.member(name)), name) for name in WEAVE_MEMBERS
            if row.member(name) > 0 and any(p != before for p in offers[name])]
    if not live:
        return _end(row=row, seat_count=seat_count, before=before, after=after,
                    forward_edge=forward_edge, rng=rng)
    return _seat(plan=plan, seats=[p for p in offers[pick(options=live, rng=rng)] if p != before],
                 rng=rng)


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
