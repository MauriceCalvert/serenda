# Degree convention: 1-based. Duration convention: whole-note units.
"""The free tail inherits the last repetition's FRAME, so it opens where the rep closed (#0472).

The fixtures here hand `departure={}` -- an episode with no next stamp to walk into -- so
they test the FRAME alone; the endpoint's own rule is `free_tail_arrival_test`.

`episode.render_finalise._assert_no_episode_crossing` was rejecting whole inventions: the
soprano sounded below the bass for ONE grid position at the start of an episode's tail.
The producing seat is here. `_free_tail_openings` used to re-derive each voice's opening
degree as `((open_deg - 1 + carried_pl) % 7) + 1` while keeping the repetition's OCTAVE --
a third frame, neither the repetition's nor its own. Taking the degree modulo seven throws
away the octave part of the carried pitch level, so a voice whose level had walked past a
seventh opened whole octaves from where it had just been, INDEPENDENTLY in each voice. Two
voices moved by different octaves can open on opposite sides of each other.

Nothing downstream catches that: the joint pair solve's hard non-crossing veto runs from
the SECOND position on, because `solver_pair` SEEDS position 0 from the two voices' first
knots and tests no vertical there. So a crossed opening is accepted by construction and
survives to the emit gate, which rejects the piece -- one grid position long, which is the
shape every sighting on #0472 records.

The invariant tested: the tail's frame IS the repetition's frame, in both voices. That is
what makes the tail open on the repetition's own last pitch, and therefore uncrossed
whenever the repetition's last vertical was (which the solve or the emit gate guarantees).
The fixtures that MUST fail a `% 7` re-derivation are the carried levels that wrap: 7, 8
and -1.
"""
from __future__ import annotations

from fractions import Fraction

from common.testing.dto_builders import a_episode_spec, a_scoring
from episode.render_free_tail_prep import _free_tail_openings
from episode.render_types import RepetitionResult
from theory.harmony import MAJOR_SCALE_ST


def _rep(*, upper_pl: int, lower_pl: int) -> RepetitionResult:
    """A repetition whose last pitch levels are the ones handed to the tail. Opening
    degrees 3 and 6 are deliberately not 1: a frame bug that cancels at degree 1 would
    otherwise pass."""
    return RepetitionResult(
        upper_degrees=(3,), upper_pitch_levels=(upper_pl,),
        lower_degrees=(6,), lower_pitch_levels=(lower_pl,),
        upper_grid=((Fraction(0), Fraction(1, 4)),),
        lower_grid=((Fraction(0), Fraction(1, 4)),),
        onset_offset=Fraction(0), total_cost=0.0,
        upper_opening_degree=3, upper_opening_octave=5,
        lower_opening_degree=6, lower_opening_octave=3,
    )


def _openings(*, upper_pl: int, lower_pl: int):
    """The tail's opening frame for a repetition that closed on these pitch levels."""
    return _free_tail_openings(
        spec=a_episode_spec(target_pitch_level=(0, 0)), scoring=a_scoring(),
        results=[_rep(upper_pl=upper_pl, lower_pl=lower_pl)],
        leader_voice=0, pair_other=1, key="C",
        departure={}, root_pc=0, scale=MAJOR_SCALE_ST,
    )


def check_a_carried_level_inside_one_octave_keeps_the_frame() -> None:
    """The easy case, which the old re-derivation also got right: nothing wraps."""
    openings = _openings(upper_pl=2, lower_pl=1)
    assert (openings.upper_open, openings.lower_open) == (3, 6), (
        "the tail's opening degrees must be the repetition's own")


def check_a_carried_level_past_a_seventh_still_keeps_the_frame() -> None:
    """The failing case. Upper pl 7 is one octave up; `((3 - 1 + 7) % 7) + 1` is 3 -- the
    same DEGREE, so the tail opened an octave BELOW where the repetition left it. Lower pl
    1 does not wrap, so only one voice moved, and the pair could open crossed."""
    openings = _openings(upper_pl=7, lower_pl=1)
    assert openings.upper_open == 3 and openings.lower_open == 6, (
        "a carried level that crosses an octave must not move the frame")
    assert openings.start_upper_pl == 7 and openings.start_lower_pl == 1, (
        "the carried levels must reach the tail intact, so pl and frame agree")


def check_a_negative_carried_level_keeps_the_frame() -> None:
    """The mirror: pl -1 wraps downward, and the old expression sent that voice an octave
    the other way."""
    openings = _openings(upper_pl=-1, lower_pl=8)
    assert (openings.upper_open, openings.lower_open) == (3, 6), (
        "a negative carried level must not move the frame either")


def check_the_tail_opens_on_the_repetition_s_own_pitch() -> None:
    """The invariant behind all three: read in the repetition's frame, the carried level
    realises the repetition's own last diatonic position, in BOTH voices. This is the
    property that makes an uncrossed close into an uncrossed tail opening."""
    rep = _rep(upper_pl=7, lower_pl=-2)
    openings = _openings(upper_pl=7, lower_pl=-2)
    upper_pos: int = rep.upper_opening_octave * 7 + (openings.upper_open - 1) \
        + openings.start_upper_pl
    lower_pos: int = rep.lower_opening_octave * 7 + (openings.lower_open - 1) \
        + openings.start_lower_pl
    assert upper_pos == rep.upper_opening_octave * 7 + (rep.upper_opening_degree - 1) \
        + rep.upper_pitch_levels[-1], "the tail's upper opening must be the rep's last pitch"
    assert lower_pos == rep.lower_opening_octave * 7 + (rep.lower_opening_degree - 1) \
        + rep.lower_pitch_levels[-1], "the tail's lower opening must be the rep's last pitch"
