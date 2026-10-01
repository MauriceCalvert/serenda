"""Falsifiable fixtures for the two prelude voice-leading siblings (thorny-issues handoff):

* C/17 -- a spun_suspension whose forced downward resolution planes a D013 parallel against the
  descending figure. ``_resolution_planes_a_parallel`` routes the resolution through the ONE
  parallel detector (L017); the must-reject fixture is the A2->G2 under A5->G5 octaves.
* Bb/22 -- a spun_parallel shadow whose per-bar seam shift (an octave count) flips the 6th-below
  into a 3rd-ABOVE the figure where a later note DROPS, crossing the voices. The side-guard
  re-octaves the shadow back below its concurrent figure note; the must-reject fixture is a
  descending figure whose drop note would otherwise be shadowed a 3rd above.
"""
from fractions import Fraction

from common.domain import Note
from realizer.spun_parallel import spin_bar_parallel
from realizer.spun_suspension import _resolution_planes_a_parallel
from register.skeleton import key_pos_midi
from tests.spun_window_fixture import a_spun_window


def _susp(prev_m: int, res_m: int, res_onset: Fraction) -> tuple[list, int]:
    """A rendered suspension: [lean (prev_m), resolution (res_m at res_onset)], last position."""
    return ([(Fraction(0), res_onset, prev_m, 1), (res_onset, Fraction(1, 4), res_m, 1)], 0)


def _fig(*pairs: tuple[float, int]) -> list:
    """Figure notes (onset, dur, midi, degree=1) at the given (onset, midi)."""
    return [(Fraction(o), Fraction(1, 8), m, 1) for o, m in pairs]


def check_suspension_resolution_into_parallel_is_flagged() -> None:
    """MUST REJECT (C/17 b18): bass suspension A2(45)->G2(43) resolving under a figure that
    descends A5(81)->G5(79) -- parallel octaves. The figure note BEFORE the resolution is the A5,
    the one AT it the G5, so the detector sees 45/81 -> 43/79, both octave, both down."""
    planes = _resolution_planes_a_parallel(
        suspended=_susp(prev_m=45, res_m=43, res_onset=Fraction(1)),
        fig_notes=_fig((0.5, 81), (1.0, 79)))
    assert planes is True


def check_suspension_resolution_without_parallel_stands() -> None:
    """MUST NOT REJECT: the same bass resolution under a figure moving to an IMPERFECT interval
    (A5->E5, a fifth away is not the octave class here) does not plane -- the suspension stands."""
    planes = _resolution_planes_a_parallel(
        suspended=_susp(prev_m=45, res_m=43, res_onset=Fraction(1)),
        fig_notes=_fig((0.5, 81), (1.0, 76)))  # 43 vs 76 = 33 % 12 = 9, a sixth -> not perfect
    assert planes is False


def check_suspension_with_no_prior_figure_note_stands() -> None:
    """MUST NOT REJECT: with no figure note before the resolution there is no motion to parallel."""
    planes = _resolution_planes_a_parallel(
        suspended=_susp(prev_m=45, res_m=43, res_onset=Fraction(1)),
        fig_notes=_fig((1.0, 79)))
    assert planes is False


def check_parallel_shadow_never_crosses_a_dropping_figure() -> None:
    """MUST REJECT a shadow that crosses (Bb/22 b22). A descending Bb figure with a previous close
    an octave up forces the per-bar seam shift +7; on the DROP note (D4=62) the pre-guard shadow
    is a 3rd above at F4=65 -- above the figure, a crossing. The side-guard re-octaves it to F3=53,
    below. Falsifiable: without the guard the drop-note shadow is 65 >= 62 and this assertion
    fails."""
    pm = key_pos_midi("Bb")
    # positions 32,30,23,21 -> midis 77,74,62,58 (F5 D5 D4 Bb3), a sharp descent at note 2.
    fig = [(Fraction(i, 8), Fraction(1, 8), pm(p), (p % 7) + 1)
           for i, p in enumerate((32, 30, 23, 21))]
    # The previous close an octave up is the second voice's own last note across the seam (its seed).
    close = Note(pitch=77, onset=Fraction(-1, 8), duration=Fraction(1, 8), voice=1, degree=1)
    window = a_spun_window(runner_notes=fig, base_pos=0, runner_above=True, compass=(36, 89), pos_midi=pm,
                           bounds=(Fraction(0), Fraction(1, 2)), prev_second=(close,))
    notes, _ = spin_bar_parallel(window, None)
    for onset, _dur, shadow, _deg in notes:
        fig_m: int = next(m for o, _d, m, _g in fig if o == onset)
        assert shadow < fig_m, (
            f"shadow {shadow} crosses figure {fig_m} at {float(onset)} -- the side-guard failed")
