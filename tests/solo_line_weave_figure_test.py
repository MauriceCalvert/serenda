"""The PRINCIPAL FIGURE the woven surface holds (finding #0513, `cello_prelude_rules_layer.md` S11).

Bach's commonest window shape covers one window in five and runs in stretches of mean 5.3-6.3; the
weave covered 0.024 in runs of ONE because every window drew its slots afresh. The fix is a figure
drawn once and HELD, and the laws it has to obey are all falsifiable from the figure and a window's
register alone -- no draw, no corpus, no composed piece. They are checked here; whether a whole piece
lands near the family's coverage is a property of the pieces and is measured with
`tools/probe_figure_hold.py`, not asserted over a distribution nobody can bound at n = 3.

Rejects per E007: a repeat link in a figure, a seat outside the figure's own window, a window of one
seat, a hold of zero windows, and a window too narrow to state the figure -- which must come back as
None and never as a figure quietly bent to fit (L030).
"""
from __future__ import annotations

import random

import pytest

from common.domain_weave import PlanWeave, WEAVE_MEMBERS, WeaveSlot
from composition_model.solo_line_weave_figure import (LineFigure, draw_figure, fits, hold_schedule,
                                                      realise)
from composition_model.solo_line_weave_seats import BASS

_SLOTS = 8
_DRAWS = 60
_HEIGHTS = range(1, 13)
# A slot's own table, shaped like a model's: the bass takes the head, the top arrives later, and what
# is left states the chord. The numbers are a FIXTURE, not a promoted measurement -- these laws hold
# whatever the shares are, and a test that needed the real ones would be testing the model file.
_HEAD = (0.55, 0.05)
_TAIL = (0.10, 0.35)


def _row(slot: int) -> WeaveSlot:
    bass, top = _HEAD if slot % 2 == 0 else _TAIL
    return WeaveSlot(slot=slot, notes=100, bass_share=bass, top_share=top,
                     members=tuple(zip(WEAVE_MEMBERS, (9, 7, 8, 3, 4))))


def _weave(slots: int = _SLOTS) -> PlanWeave:
    return PlanWeave(rows=tuple(_row(slot) for slot in range(slots)),
                     strikes_bass=((1, 40), (2, 30)), strikes_top=((0, 5), (1, 50)),
                     forced_share=0.88, two_seats_lower_share=0.2)


def _figures(*, height: int, draws: int = _DRAWS) -> list[LineFigure]:
    weave = _weave()
    return [draw_figure(weave=weave, height=height, root_offset=seed % 7,
                        rng=random.Random(seed)) for seed in range(draws)]


def _seats(*, height: int, floor: int = 36) -> tuple[int, ...]:
    """A window's seats as MIDI, spaced like a major scale from its bass anchor upward."""
    steps = (2, 2, 1, 2, 2, 2, 1)
    out = [floor]
    for index in range(height):
        out.append(out[-1] + steps[index % len(steps)])
    return tuple(out)


# --------------------------------------------------------------------- the figure itself

def check_a_drawn_figure_opens_on_its_bass_and_states_no_repeat() -> None:
    """The two things the corpus forbids a held figure, enforced where it is drawn.

    It opens on the bass because a stretch whose figure never touched the lower strand silences one
    half of a compound melody for bars at a time, and it repeats no note because Bach's repeat rate
    is 25 links in 2280 -- 0.0110 -- and a repeat inside a held figure is one per window of every
    stretch (#0491)."""
    for height in _HEIGHTS:
        for figure in _figures(height=height):
            assert figure.seats[0] == BASS, f"height {height}: {figure.seats} does not open on its bass"
            assert all(a != b for a, b in zip(figure.seats, figure.seats[1:])), (
                f"height {height}: {figure.seats} states a repeat link")
            assert len(figure.seats) == _SLOTS, f"{figure.seats} is not {_SLOTS} slots"


def check_a_figures_profile_reads_off_its_seats() -> None:
    """A seat move of 0, 1 or 2-and-more IS its own profile token, which is what lets a window hold
    the SHAPE by holding the path. The claim is about both scales, so it is checked over a window
    seated like one."""
    for height in _HEIGHTS:
        seats = _seats(height=height)
        for figure in _figures(height=height, draws=12):
            for token, (a, b) in zip(figure.profile, zip(figure.seats, figure.seats[1:])):
                gap = seats[b] - seats[a]
                assert abs(token) == (1 if abs(gap) <= 2 else 2) and (token > 0) == (gap > 0), (
                    f"seats {seats[a]}->{seats[b]} is {gap} semitones but the profile says {token}")


@pytest.mark.parametrize("seats, height, why", [
    ((0, 3, 3, 5), 6, "states a repeat link"),
    ((0, 3, 9, 5), 6, "leaves its own window"),
    ((0, 1), 0, "a window of at least two seats"),
])
def check_a_malformed_figure_is_refused(seats: tuple[int, ...], height: int, why: str) -> None:
    """REJECT: each refusal names itself, so a later reader cannot mistake one for another."""
    with pytest.raises(AssertionError) as caught:
        LineFigure(seats=seats, height=height)
    assert why in str(caught.value), str(caught.value)


# --------------------------------------------------------------------- holding it on a window

def check_a_held_window_writes_the_figures_own_shape() -> None:
    """THE LAW OF THE HOLD. Whatever a held window's register, the shape it writes is the figure's --
    that is the quantity #0513 measures, and it is guaranteed here rather than hoped for."""
    weave = _weave()
    for figure in _figures(height=9, draws=20):
        for height in _HEIGHTS:
            found = realise(weave=weave, figure=figure, seats=_seats(height=height), root_offset=2,
                            before=None, rng=random.Random(height))
            if found is None:
                continue
            assert LineFigure(seats=found, height=height).profile == figure.profile, (
                f"a window of {height + 1} seats wrote {found}, not the figure {figure.seats}")


def check_a_held_window_keeps_the_strands_and_moves_by_one_seat() -> None:
    """The bass holds its slots at the floor, the roof holds its slots at the ceiling, and every seat
    between them sits within ONE of the figure's own -- Bach's own re-voicing reach, 39 moves of 43
    by step (`solo_line_tiles.refits`)."""
    weave = _weave()
    for figure in _figures(height=7, draws=20):
        for height in _HEIGHTS:
            found = realise(weave=weave, figure=figure, seats=_seats(height=height), root_offset=0,
                            before=None, rng=random.Random(height + 99))
            if found is None:
                continue
            for slot, (was, now) in enumerate(zip(figure.seats, found)):
                wanted = BASS if was == BASS else (height if was == figure.height else None)
                assert now == wanted if wanted is not None else abs(now - was) <= 1, (
                    f"slot {slot}: the figure sits at {was} and the window wrote {now}")


def check_a_held_window_never_restates_the_one_before_it() -> None:
    """Holding a contour is not repeating a bar: Bach is 40 of 42 bars DISTINCT on exact intervals,
    and over a pedal, where the seats do not move at all, an unmoved path would be a literal loop --
    which the piece checker refuses as `literal_repeat`."""
    weave = _weave()
    for figure in _figures(height=6, draws=20):
        seats = _seats(height=8)
        first = realise(weave=weave, figure=figure, seats=seats, root_offset=4, before=None,
                        rng=random.Random(7))
        if first is None:
            continue
        sounded = tuple(seats[p] for p in first)
        again = realise(weave=weave, figure=figure, seats=seats, root_offset=4, before=sounded,
                        rng=random.Random(7))
        assert again is None or tuple(seats[p] for p in again) != sounded, (
            f"the window restated {sounded} note for note")


def check_a_window_that_cannot_state_the_figure_says_so() -> None:
    """REJECT, and it is the L030 half: a window too narrow comes back as None -- the stretch is the
    poorer for it and the window draws as any free one does -- never as a figure bent to fit."""
    weave = _weave()
    wide = LineFigure(seats=(0, 5, 0, 3, 5, 2, 5, 1), height=5)
    assert not fits(figure=wide, height=1), "a window of two seats cannot state a figure spanning six"
    assert realise(weave=weave, figure=wide, seats=_seats(height=1), root_offset=0, before=None,
                   rng=random.Random(1)) is None, "a window with no room returned a realisation"


def check_room_and_the_draw_agree() -> None:
    """`fits` decides where a stretch is LAID before a note of it is drawn, so it may never claim
    room the draw then cannot use: wherever it says yes, the draw returns a realisation."""
    weave = _weave()
    for figure in _figures(height=8, draws=20):
        for height in _HEIGHTS:
            if not fits(figure=figure, height=height):
                continue
            assert realise(weave=weave, figure=figure, seats=_seats(height=height), root_offset=1,
                           before=None, rng=random.Random(height)) is not None, (
                f"`fits` claimed a window of {height + 1} seats could state {figure.seats}")


# --------------------------------------------------------------------- the stretches

def check_a_stretch_runs_the_dials_length_at_the_familys_coverage() -> None:
    """With room everywhere, every stretch is exactly the dial long and they cover the family's own
    0.200 -- the spine BWV 1007 and 1009 give to three decimals over two metres and two grains."""
    for hold in (4, 6, 8):
        held = hold_schedule(room=(True,) * 600, hold=hold)
        runs = _runs(held=held)
        assert set(runs) == {hold}, f"hold {hold}: runs {sorted(set(runs))}, not all {hold}"
        assert abs(sum(held) / len(held) - 0.200) < 0.01, (
            f"hold {hold}: coverage {sum(held) / len(held):.3f} away from the family's 0.200")


def check_a_stretch_is_laid_only_where_every_window_can_state_the_figure() -> None:
    """A stretch broken in the middle by a window a third wide is not a stretch. The placement reads
    the register first, which is S10.3c's rule for a device: drawn whole, and laid only where it
    fits."""
    room = tuple(index % 11 != 3 for index in range(300))
    held = hold_schedule(room=room, hold=6)
    assert not any(held[index] and not room[index] for index in range(len(room))), (
        "a stretch was laid across a window with no room for the figure")
    assert any(held), "the gaps leave runs of seven; a stretch belongs in them"
    assert not any(hold_schedule(room=tuple(index % 5 != 3 for index in range(300)), hold=6)), (
        "a gap every five windows leaves no run of six, so nothing may be laid at all")


def check_a_hold_of_no_windows_is_refused() -> None:
    """REJECT: a dial the operator can lengthen is still a dial with a floor."""
    with pytest.raises(AssertionError) as caught:
        hold_schedule(room=(True,) * 50, hold=0)
    assert "at least one window" in str(caught.value), str(caught.value)


def _runs(*, held: tuple[bool, ...]) -> list[int]:
    """The lengths of the runs of consecutive held windows."""
    found: list[int] = []
    run = 0
    for one in held:
        run = run + 1 if one else 0
        if run == 1:
            found.append(1)
        elif run > 1:
            found[-1] = run
    return found
