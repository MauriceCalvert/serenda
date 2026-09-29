"""The leader's continuation under a delayed entry (#0500).

The operator's 2026-09-21 ruling: *"the first voice carries on its companion line while the
second finishes its statement past the barline."* These pin the three things that ruling
implies and that nothing else in the suite states -- WHICH slice of cs1 the leader plays, that
the slice covers the overhang exactly, and that a delayed entry's follower now sounds its whole
subject instead of being cut at the claimed bar.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.domain import LINK_DEVICE
from common.testing.dto_builders import a_arc, a_entry_spec, a_pair, a_scoring
from counterpoint.stretto_tail import cs1_tail, entry_overhang, slide_chain_admissible
from episode.episode_planner_build import _plan_one_episode
from tests.formed_scoring import formed

_Q = Fraction(1, 4)


def _pair():
    """A four-crotchet subject with a coextensive cs1, which is what the law requires."""
    return a_pair(
        subject_degrees=[1, 2, 3, 4], subject_pitch_levels=[0, 1, 2, 3],
        subject_durations=[_Q, _Q, _Q, _Q],
        cs1_degrees=[5, 6, 7, 8], cs1_pitch_levels=[4, 5, 6, 7],
        cs1_durations=[_Q, _Q, _Q, _Q],
    )


def check_the_tail_is_cs1s_last_delay_of_time() -> None:
    """The slice is cs1's TAIL, not its head: the follower is sounding the subject's last
    `delay` there, and cs1's tail is the line certified against the subject's tail."""
    degrees, durations, levels = cs1_tail(pair=_pair(), delay=Fraction(1, 2))
    assert degrees == [7, 8], f"expected cs1's last two degrees, got {degrees}"
    assert levels == [6, 7], f"expected cs1's last two pitch levels, got {levels}"
    assert sum(durations, Fraction(0)) == Fraction(1, 2)


def check_a_straddling_note_is_truncated_at_its_head() -> None:
    """A delay that does not fall on a cs1 note boundary still covers the overhang EXACTLY --
    the note crossing the cut enters short. A gap here would print as a rest and an overlap
    would trip `output.rest_fill`'s same-voice cover assertion."""
    degrees, durations, _levels = cs1_tail(pair=_pair(), delay=Fraction(3, 8))
    assert sum(durations, Fraction(0)) == Fraction(3, 8)
    assert durations[0] == Fraction(1, 8), (
        f"the note straddling the cut kept its whole length: {durations[0]}"
    )
    assert degrees == [7, 8]


def check_a_delay_of_the_whole_subject_is_refused() -> None:
    """MUST REJECT: a follower that opens at or after its leader has finished is not a stretto,
    and there would be no certified vertical for the continuation to sound."""
    with pytest.raises(AssertionError):
        cs1_tail(pair=_pair(), delay=Fraction(1))


def check_a_cs1_shorter_than_its_subject_is_refused() -> None:
    """MUST REJECT: the slice is taken by SUBJECT offset, so a cs1 that does not run the
    subject's length cannot be indexed by one -- fail loudly rather than seat a wrong note."""
    short = a_pair(
        subject_degrees=[1, 2, 3, 4], subject_pitch_levels=[0, 1, 2, 3],
        subject_durations=[_Q, _Q, _Q, _Q],
        cs1_degrees=[5, 6], cs1_pitch_levels=[4, 5], cs1_durations=[_Q, _Q],
    )
    with pytest.raises(AssertionError):
        cs1_tail(pair=short, delay=Fraction(1, 2))


def check_an_undelayed_entry_overhangs_nothing() -> None:
    """The whole change is inert off the delayed path -- this is what keeps every other
    treatment of every genre byte-identical."""
    assert entry_overhang(
        pair=_pair(), delay=None, entry_bars=1, bar_length=Fraction(1),
    ) == Fraction(0)


def check_the_overhang_is_the_time_the_claim_does_not_cover() -> None:
    """One bar granted, a subject filling it and a half-bar delay: the entry sounds half a bar
    past its claim, and that half bar is what the next span carries as its start_offset."""
    assert entry_overhang(
        pair=_pair(), delay=Fraction(1, 2), entry_bars=1, bar_length=Fraction(1),
    ) == Fraction(1, 2)


def check_a_whole_bar_delay_is_not_refused() -> None:
    """A canonic delay of a whole bar is legitimate -- the octave canon imitates at exactly
    that. An early draft asserted overhangs below one bar and broke the octave-canon planner
    test; this pins the lesson so it is not re-introduced."""
    assert entry_overhang(
        pair=_pair(), delay=Fraction(1), entry_bars=1, bar_length=Fraction(1),
    ) == Fraction(1)


# ---------------------------------------------------------------------------
# #0526: the entry's own start_offset, and the chain walk that grants it.
#
# #0500 gave the EPISODE a start_offset and the entry none, so an overhang
# reaching another stamp had nowhere to go and was denied -- cutting the very
# follower this file's ruling exists to complete. These pin the symmetric half.
# ---------------------------------------------------------------------------


def check_a_slid_undelayed_entry_owes_its_slide_back() -> None:
    """An entry entered late SLIDES entire; it is never compressed. A plain statement whose
    subject exactly fills its bar therefore sounds past that bar by precisely the slide -- which
    is what makes the chain propagate, and what the walk below has to look ahead for."""
    assert entry_overhang(
        pair=_pair(), delay=None, entry_bars=1, bar_length=Fraction(1),
        start_offset=Fraction(1, 4),
    ) == Fraction(1, 4)


def check_a_slid_delayed_entry_owes_the_slide_AND_the_delay() -> None:
    """The two terms add. A mirror stretto entered a quarter late, whose follower opens a half
    bar in, owes three quarters past its claimed bar -- this is `G/1008`'s second pile entry,
    the case that proves the chain is not one step deep."""
    assert entry_overhang(
        pair=_pair(), delay=Fraction(1, 2), entry_bars=1, bar_length=Fraction(1),
        start_offset=Fraction(1, 4),
    ) == Fraction(3, 4)


def check_an_unslid_undelayed_entry_is_still_inert() -> None:
    """The byte-identity guard restated with the new parameter present: an entry that is
    neither delayed nor slid overhangs nothing, so every genre off the stretto path renders
    to the tick as it did. `duetto G/1003` and `G/1005` are byte-identical on this."""
    assert entry_overhang(
        pair=_pair(), delay=None, entry_bars=1, bar_length=Fraction(1),
        start_offset=Fraction(0),
    ) == Fraction(0)


def check_an_overhang_into_a_free_bar_is_granted() -> None:
    """Nothing claims the next bar, so the EPISODE there carries it as its own start_offset --
    #0500's original case, which must keep working."""
    assert slide_chain_admissible(
        bar=10, entry_bars=1, movable_bars=frozenset({10}), immovable_bars=frozenset({40}),
    )


def check_the_walk_follows_a_run_of_development_causes() -> None:
    """The exhibition's PILE: `arrival`, `pile`, `trade` in three consecutive bars. Each is
    entered late in turn and the residue lands in the episode after them, so the whole chain is
    admissible. This is the measured shape of all six duetto denials."""
    assert slide_chain_admissible(
        bar=28, entry_bars=1,
        movable_bars=frozenset({28, 29, 30, 31}), immovable_bars=frozenset({49}),
    )


def check_an_overhang_onto_a_cadence_is_REFUSED() -> None:
    """The fixture the gate must reject. A cadence is the spine's, placed before any entry is
    built and not the development's to enter late -- so the overhang has nowhere to go and the
    denial stands, exactly as it did before #0526."""
    assert not slide_chain_admissible(
        bar=47, entry_bars=1, movable_bars=frozenset({47}), immovable_bars=frozenset({48}),
    )


def check_a_chain_that_ENDS_on_a_cadence_is_refused_at_its_SOURCE() -> None:
    """The second fixture the gate must reject, and the reason the walk exists at all rather
    than a one-bar look. Bars 30 and 31 could each be entered late, but 32 is a cadence -- so
    granting at 29 would slide 31 into a bar that cannot pay, and 31's OWN material would be
    the thing truncated. Trading a cut stretto follower for a cut plain statement is the worse
    of the two, so the whole chain is refused where it starts."""
    assert not slide_chain_admissible(
        bar=29, entry_bars=1,
        movable_bars=frozenset({29, 30, 31}), immovable_bars=frozenset({32}),
    )


def check_the_walk_steps_by_the_entrys_own_width() -> None:
    """A two-bar subject steps two bars at a time, so a cause sitting at bar+1 is not in the
    chain at all -- it is inside the entry, not after it. Stepping by one would read the wrong
    bar and refuse a chain that is fine."""
    assert slide_chain_admissible(
        bar=10, entry_bars=2,
        movable_bars=frozenset({10, 11}), immovable_bars=frozenset({13}),
    )


def _episode_after_slid_entry(*, overhang: Fraction, gap_bars: int) -> None:
    """Plan the episode that follows the LAST entry of a slid pile at bar 23. The entry was
    entered two whole bars late and carries a half-bar delay, so it sounds `overhang` past its
    claimed bar -- the shape of duetto D/37 --subject prize_C_42_09. Nothing past the room
    check is read, so the remaining arguments are inert; the scoring still carries the
    formation its one-body hands match (`keyboard_2`), as an episode past that check reads it."""
    slid = replace(
        a_entry_spec(bar=23, treatment="stretto", delay=Fraction(1, 2), entry_bars=1),
        start_offset=Fraction(2), overhang=overhang)
    _plan_one_episode(
        gap_idx=0, gap_start=24, gap_bars=gap_bars, key_journey=[(1, "D")], skeletons={},
        pair=_pair(), voice_count=2, total_bars=47, arc=a_arc(), scoring=formed(a_scoring(), formation="keyboard_2"),
        scope="extended", bl=Fraction(1), transforms=[], device=LINK_DEVICE,
        previous_entry=slid, next_entry=None)


def check_an_episode_the_chain_overhangs_ENTIRELY_is_refused() -> None:
    """The fixture the room check must reject. A seven-bar pile's delays summed to 5/2 and the
    chain walk, being bar arithmetic, handed all of it to a 2-bar episode: its first repetition
    would open half a bar AFTER the episode ends, and the entry's own material would run into
    the next stamp. Refused where the gap is planned, naming the chain -- not two modules later
    by the renderer's OVERRUN assert, which blamed #0499."""
    with pytest.raises(AssertionError, match="has NO ROOM"):
        _episode_after_slid_entry(overhang=Fraction(5, 2), gap_bars=2)


def check_an_episode_the_chain_fills_EXACTLY_is_refused() -> None:
    """The boundary, and the second fixture the check must reject: a residue exactly as long as
    the gap leaves an episode of zero length, which has no span to open in either."""
    with pytest.raises(AssertionError, match="has NO ROOM"):
        _episode_after_slid_entry(overhang=Fraction(2), gap_bars=2)
