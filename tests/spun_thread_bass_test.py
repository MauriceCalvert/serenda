"""Falsifiable tests for the threaded-spin active bass (design 4.4) -- the RED D013 fixtures.

The bass sounds the wheel roots on strong beats over an active descending-fifths line, made
parallel-safe CONSTRUCTIVELY (a narrowed parallel-perfect veto on the strong-beat skeleton +
seam vetoes), never a detect-only validator. Each check ships a fixture where the NAIVE bass
(the root on the downbeat, or a perfect seam) WOULD parallel, and proves the veto forbids it.
"""
from checker.piece_checker_parallels import is_parallel_perfect_pair
from common.constants import PIECE_PERFECT_SEMITONE_CLASSES
from common.testing.dto_builders import a_instrument
from figuration.spun_thread_bass import _bass_pos

_LH = a_instrument(name="lh", sounding_low=29, sounding_high=65)
_C_MAJOR: frozenset[int] = frozenset({0, 4, 7})


def check_bass_vetoes_the_paralleling_root_on_the_downbeat():
    """RED D013. The figure moves 74->72 into the downbeat over a held bass of 50 (74/50 is an
    octave-class 24). The NAIVE downbeat root would be C = 48, making 72/48 another octave in
    the same direction -- a parallel octave. The veto must forbid 48 and seat a parallel-SAFE
    tone instead. Falsifiable: drop the veto and _bass_pos returns 48, which parallels."""
    m = _bass_pos(
        pcs=_C_MAJOR, root_pc=0, is_downbeat=True, fig_here=72, fig_before=74,
        prev_bass=50, seam_fig=None, walk_target=52, fig_is_upper=True, inst=_LH)
    assert not is_parallel_perfect_pair(a1=74, b1=50, a2=72, b2=m), (m, "parallels the figure")
    assert m < 72, (m, "must stay below the figure (walk side, L004)")
    assert m % 12 in _C_MAJOR, (m, "must be a chord tone")


def check_bass_takes_the_root_on_the_downbeat_when_safe():
    """With no parallel risk (an opening, prev_bass None) the downbeat still prefers the ROOT --
    the audible circle of fifths. Falsifiable: a bass that never states the root fails."""
    m = _bass_pos(
        pcs=_C_MAJOR, root_pc=0, is_downbeat=True, fig_here=72, fig_before=None,
        prev_bass=None, seam_fig=None, walk_target=48, fig_is_upper=True, inst=_LH)
    assert m % 12 == 0, (m, "downbeat should state the root when unconstrained")


def check_seam_bass_is_imperfect_against_the_figure():
    """At a span boundary (seam_fig set) the bass forms an IMPERFECT interval with the seam
    figure note, so the boundary cannot be one end of a parallel perfect into the abutting
    phase. Here the figure's seam note is 72 (C); a perfect open would be C/G (a fifth, ic 7) or
    C/C (octave). The veto must seat a third/sixth instead. Falsifiable: drop the seam term and
    the bass takes the root C (an octave, perfect)."""
    m = _bass_pos(
        pcs=_C_MAJOR, root_pc=0, is_downbeat=True, fig_here=72, fig_before=None,
        prev_bass=None, seam_fig=72, walk_target=52, fig_is_upper=True, inst=_LH)
    assert (72 - m) % 12 not in PIECE_PERFECT_SEMITONE_CLASSES, (m, "seam vertical must be imperfect")


def check_bass_stays_above_a_low_figure_in_a_bass_led_span():
    """In a bass-led span the figure is LOW and the root line sits ABOVE it (fig_is_upper
    False), so voice 0 stays above voice 1 (L004). Falsifiable: a bass placed below the low
    figure crosses the voices."""
    m = _bass_pos(
        pcs=_C_MAJOR, root_pc=0, is_downbeat=True, fig_here=40, fig_before=None,
        prev_bass=None, seam_fig=None, walk_target=64, fig_is_upper=False, inst=_LH)
    assert m > 40, (m, "the root line must sit above the low figure")
