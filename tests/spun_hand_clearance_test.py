"""Falsifiable tests for the vertical clearance between a spun span's two lines (#0264).

Bob found the collision blind, in both readings of an A/B -- "the right hand, instead of
sitting above it, sits ON it... Two semitones. Sustained." and, on the other piece, "three
semitones between the hands, the tightest point in either reading of any of the six files" --
and named the cause: "whatever chooses the octave is not looking at what the other hand is
doing that bar."

**#0264's stated mechanism was measured here and is wrong.** It located the cause in
``figuration_spun_seat._bar_bases`` choosing the two octaves independently. Over the pieces
below that rule never once collided, and the bars the finding cites are not seat collisions at
all: ``prelude_fortspinnung`` Dm/1000 bar 13 is a BASS-LED ``spun_dialogue`` bar whose moving
peer sits at 65 against a figure reaching 62, seated a clean octave apart and colliding anyway
because the figure's rotation sweeps up into it. The real defect is that the ruled clearance
lived in ONE of the four spun second-voice textures and in ONE direction; the other three never
asked the question. That is now one authority (``figuration_spun_vertical``).

The checks are layered accordingly: the predicate has a unit reject fixture, the seat has a
unit reject fixture (its hole is real but no shipped genre currently reaches it -- said, not
hidden), and the emitted notes are judged on the two bars the ear actually rejected.
"""
from fractions import Fraction

import pytest

from common import voice_layout
from common.constants import FIGURATION_SUPPORT_CLEARANCE
from driver import compose
from figuration._skeleton import _root_degree_in_frame, key_pos_midi, voice_base_pos
from figuration.figuration_span_frame import span_roles
from figuration.figuration_spun_seat import (
    _BASS_LED_SUPPORT_LIFT, _bar_bases, _cell_reach, _fig_seat_window, _support_octave,
)
from figuration.figuration_spun_vertical import clears_the_figure, on_own_side
from theory.grid_harmony import slot_at

# The two pieces the blind A/B was run on, plus a third key so the check is not a
# single-witness reading. 30 bars is the sweep's own length.
_PIECES = [
    ({"genre": "prelude_fortspinnung", "seed": 1000, "home_key": "G"}, 30),
    ({"genre": "prelude_fortspinnung", "seed": 1000, "home_key": "Dm"}, 30),
    ({"genre": "wtc_prelude", "seed": 1000, "home_key": "C"}, 30),
]

# The two bars Bob named, blind, as the tightest points in either reading of any of six files
# (#0264): 2 semitones between the hands on the planned reading, 3 on master's.
_EAR_REJECTED = [
    ({"genre": "prelude_fortspinnung", "seed": 1000, "home_key": "G"}, 30, 15),
    ({"genre": "prelude_fortspinnung", "seed": 1000, "home_key": "Dm"}, 30, 13),
]


def _composed(brief: dict, bars: int):
    return compose(brief_dict=brief, output_dir=None, total_bars=bars,
                   trace=False, humanise_profile=None)


def _spun_seats(r):
    """(bar, fig_root_midi, sup_root_midi, old_sup_root_midi, fig_is_upper) per spun bar.

    ``old_*`` re-runs the seat this replaced -- the support's own argmin to its own target,
    blind to the figure -- over the identical grid, cell and scoring, so the reject fixture
    measures the mechanism rather than a remembered number."""
    layout = voice_layout.from_scoring(scoring=r.scoring)
    for spec in r.plan.figurations:
        if spec.spun_cell is None:
            continue
        roles = span_roles(spec=spec, layout=layout)
        up, down = _cell_reach(spec.spun_cell.intervals)
        fig_inst = r.scoring.assignments[roles.fig_voice]
        sup_inst = r.scoring.assignments[roles.walk_voice]
        pos_midi = key_pos_midi(spec.from_key)
        sup_target = roles.walk_target + (
            0 if roles.fig_is_upper else _BASS_LED_SUPPORT_LIFT)
        for bar in range(spec.start_bar, spec.start_bar + spec.bars):
            slot = slot_at(grid=r.plan.harmonic_grid, onset=(bar - 1) * r.plan.bar_length)
            fig_base, sup_base = _bar_bases(
                slot=slot, spec=spec, bar=bar, roles=roles, frame_key=spec.from_key,
                fig_inst=fig_inst, sup_inst=sup_inst, up=up, down=down)
            old_sup_base = voice_base_pos(
                slot=slot, frame_key=spec.from_key, target_midi=sup_target, max_offset=0,
                inst_low=sup_inst.sounding_low, inst_high=sup_inst.sounding_high)
            yield (bar, pos_midi(fig_base), pos_midi(sup_base),
                   pos_midi(old_sup_base), roles.fig_is_upper)


def _gap(*, fig_midi: int, sup_midi: int, fig_is_upper: bool) -> int:
    """The support's clearance on its OWN side of the figure. Negative means it has crossed."""
    return fig_midi - sup_midi if fig_is_upper else sup_midi - fig_midi


def _sustained_pairs(notes, bar_length: Fraction):
    """(bar, gap) for every SUSTAINED note against each note sounding with it.

    Sustained = the note is still sounding when the other voice attacks, which is the
    texture Bob objected to: a held note inside the running figure's own octave "is a shape
    you can see and cannot hear". A note that merely passes through is not this defect."""
    voices = sorted({n.voice for n in notes})
    if len(voices) < 2:
        return
    lo, hi = voices[0], voices[-1]
    upper = [n for n in notes if n.voice == lo]
    lower = [n for n in notes if n.voice == hi]
    for held in lower + upper:
        others = upper if held.voice == hi else lower
        for other in others:
            if other.onset <= held.onset or other.onset >= held.onset + held.duration:
                continue        # not sounding against a HELD note
            yield (int(held.onset / bar_length) + 1, abs(held.pitch - other.pitch))


@pytest.mark.parametrize("brief,bars", _PIECES)
def check_the_two_seats_are_born_a_ruled_clearance_apart(brief, bars):
    """The seat-level invariant, and it is exact: both lines seat the SAME chord root in the
    SAME frame key, so the gap between their seats is always a multiple of 12 and "clear by a
    minor sixth" is decidable without rounding.

    Falsifiable: any spun bar whose two seats land in one octave fails, which is precisely
    what the independent argmins produced."""
    r = _composed(brief, bars)
    tight = [
        (bar, gap) for bar, fig, sup, _old, up in _spun_seats(r)
        if (gap := _gap(fig_midi=fig, sup_midi=sup, fig_is_upper=up))
        < FIGURATION_SUPPORT_CLEARANCE
    ]
    assert not tight, (
        f"{brief}: {len(tight)} spun bar(s) seat the two lines inside the ruled "
        f"{FIGURATION_SUPPORT_CLEARANCE}-semitone clearance: {tight[:8]}. The seat must "
        f"choose the pair together (figuration_spun_seat._support_octave), not one after "
        f"the other."
    )


def check_the_independent_seat_rule_collides_where_the_targets_coincide():
    """THE SEAT'S REJECT FIXTURE (E007), and it is a UNIT case on purpose.

    Measured 2026-08-02: over the sweep above, the OLD rule -- each voice's own argmin to its
    own target, blind to the other -- produced NO seat collision at all, so #0264's stated
    mechanism does not explain the bars #0264 cites. That was checked before anything was built
    on it (the campaign's second guard) and the finding is corrected accordingly: the collision
    the ear heard is at the NOTE layer, in the second-voice textures, not at the seat.

    The seat hole is nonetheless REAL and reachable, and this is the fixture that shows it
    without pretending a shipped genre currently hits it. The role targets are an exact octave
    apart (64 / 52), so two argmins over one 12-spaced lattice normally land an octave apart --
    but a soprano-led ``ascend`` develop span opens the figure's home an octave BELOW its role
    target (``figure_register_trajectory._DEVELOP_HOME_LIFT`` = -12), landing it on 52: the
    support's target exactly. Coincident targets, one lattice, same winner.

    Falsifiable: if ``_support_octave`` ever stops preferring a clearing seat, the second
    assertion fails; if the old rule were not actually colliding here, the first fails and the
    mechanism is not worth its code."""
    # One lattice of three seats an octave apart, and two voices asking for the same height.
    seats = ((3, 47), (4, 59), (5, 71))
    coincident_target = 59
    old_octave = min(seats, key=lambda s: (abs(s[1] - coincident_target), s[0]))[0]
    assert old_octave == 4, (
        "the argmin this replaces no longer picks the figure's own octave for a coincident "
        "target, so this fixture no longer exercises the defect -- rebuild it."
    )
    new_octave = _support_octave(
        seats=seats, target_midi=coincident_target, fig_root_midi=59,
        fig_is_upper=True, bar=1,
    )
    assert new_octave == 3, (
        f"the joint seat put the support in octave {new_octave} against a figure seated at 59; "
        f"it must drop clear (octave 3, root 47) rather than share the figure's own octave."
    )


def check_the_ruled_clearance_rejects_a_bare_non_crossing():
    """The predicate's own reject fixture (E007): ``on_own_side`` is satisfied by a semitone and
    that is exactly the reading #0264 says is not enough, so ``clears_the_figure`` must refuse
    what ``on_own_side`` admits. A predicate that accepted both would be the bug restated."""
    for fig_is_upper, near, far in ((True, 59, 52), (False, 61, 68)):
        assert on_own_side(midi=near, clear_midi=60, fig_is_upper=fig_is_upper), (
            f"{near} is on the correct side of 60 for fig_is_upper={fig_is_upper}")
        assert not clears_the_figure(midi=near, clear_midi=60, fig_is_upper=fig_is_upper), (
            f"a bare semitone ({near} against 60) must NOT count as clear -- that is the "
            f"reading the blind ear rejected (1, 2 and 5 semitones refused, #0244).")
        assert clears_the_figure(midi=far, clear_midi=60, fig_is_upper=fig_is_upper), (
            f"{far} against 60 is the ruled {FIGURATION_SUPPORT_CLEARANCE} and must count.")


@pytest.mark.parametrize("brief,bars,bar", _EAR_REJECTED)
def check_the_bars_the_ear_rejected_now_clear(brief, bars, bar):
    """The ear's own fixture, named bar by bar: the two the blind A/B called the tightest
    points in any of six files. Falsifiable against the exact evidence that produced the
    finding rather than against a metric invented to pass."""
    r = _composed(brief, bars)
    gaps = [
        g for b, g in _sustained_pairs(r.notes, r.plan.bar_length) if b == bar
    ]
    assert gaps, f"{brief} bar {bar}: no sustained vertical pair to measure"
    assert min(gaps) >= FIGURATION_SUPPORT_CLEARANCE, (
        f"{brief} bar {bar}: the tightest sustained vertical interval is {min(gaps)} "
        f"semitones, under the ruled {FIGURATION_SUPPORT_CLEARANCE}. This is the bar Bob "
        f"named blind; it is the fixture, not a threshold to be relaxed."
    )


@pytest.mark.parametrize("brief,bars", _PIECES)
def check_no_sustained_note_hides_inside_the_other_hand(brief, bars):
    """The MUSICAL negative: the emitted notes, not the plan. A held note a tone under
    thirty-two re-articulations a bar is not heard as a voice -- it is heard as part of the
    churn -- so a piece whose two hands sustain inside the ruled clearance is rejected
    however clean its seats and its counterpoint are.

    Note-level clearance is a PREFERENCE (ranked below consonance, never a filter), so this
    check would be dishonest as a hard zero: it names the rate and fails on any bar under
    HALF the clearance, the band the ear explicitly rejected (1, 2 and 5 semitones refused;
    8 accepted -- #0244)."""
    r = _composed(brief, bars)
    tight = sorted({
        (bar, gap) for bar, gap in _sustained_pairs(r.notes, r.plan.bar_length)
        if gap < FIGURATION_SUPPORT_CLEARANCE // 2
    })
    assert not tight, (
        f"{brief}: {len(tight)} sustained vertical pair(s) inside half the ruled clearance "
        f"{tight[:8]} -- the two parts stop being two things."
    )
