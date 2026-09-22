"""What a figure window's SLOT weighs a note at each of its seats (M007 companion of `solo_line_weave_figure`).

The weave places its two strands at their own slots and fills the rest by chord function
(`solo_line_weave`); a HELD window cannot deal its slots out that way, because the figure has already
said which seat each slot takes and the only question left is which of the seats within reach of it.
So the same table is read the other way round -- per SEAT rather than per ROLE -- and that reading
lives here.

**The division that keeps the strands audible.** A slot's `bass_share` and `top_share` are shares of
every note the mine saw there. So the two ends of the window take their own share and everything
between them divides what is left: first by the function it states, and then evenly over the seats
that state it. The slot's `members` are read as the function of that remainder, which they are NOT
quite: the mine counts the function of EVERY note at the slot, the two strands' included
(`stat_slots`), so a slot whose strands are chord tones lends its filler their chord share
(`cello_prelude_rules_layer.md` S5, the #0491 residue). The second
division is not a detail. Dropping it gave a member with four interior seats four times its measured
mass, and the first build of the held figure sank into the bottom of its own register for three bars
at a time.
"""
from __future__ import annotations

from common.domain_weave import MEMBER_STEPS, WEAVE_MEMBERS, WeaveSlot
from composition_model.solo_line_draw import pick
from rng import RngSource

_STEPS: int = 7
BASS: int = 0                   # the seat position that IS the bar's bass anchor


def pick_seat(*, row: WeaveSlot, live: list[int], height: int, root_offset: int,
              rng: RngSource) -> int:
    """One of `live`, weighted as the model's own slot weighs what a note there states."""
    assert live, "a slot with no live seat -- the caller decides reachability before the draw"
    return pick(options=[(weight(row=row, position=p, height=height, root_offset=root_offset), p)
                         for p in live], rng=rng)


def weight(*, row: WeaveSlot, position: int, height: int, root_offset: int) -> float:
    """What this slot weighs a note at this seat: the strands by their own share, an interior seat by
    the share its chord function takes of everything that is neither, split over its own seats."""
    assert row.bass_share + row.top_share <= 1.0, (
        f"slot {row.slot}: bass {row.bass_share} and top {row.top_share} share more than every note "
        f"at the slot; the mine counts a note as one strand or as filler, never as both")
    if position == BASS:
        return row.bass_share
    if position == height:
        return row.top_share
    name = member(position=position, root_offset=root_offset)
    seats = [p for p in range(1, height) if member(position=p, root_offset=root_offset) == name]
    rest = 1.0 - row.bass_share - row.top_share
    return rest * row.member(name) / _members(row=row) / len(seats)


def _members(row: WeaveSlot) -> int:
    return sum(count for _name, count in row.members)


def member(*, position: int, root_offset: int) -> str:
    """Which chord function a diatonic seat above the bar's anchor states. The five names partition
    the seven steps, so every seat states exactly one."""
    step = (position + root_offset) % _STEPS  # lawcheck: L028 diatonic-degree wrap
    found = [name for name in WEAVE_MEMBERS if step in MEMBER_STEPS[name]]
    assert len(found) == 1, f"diatonic step {step} states {found}; the members must partition {_STEPS}"
    return found[0]
