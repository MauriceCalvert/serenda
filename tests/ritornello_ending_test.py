"""Ritornello ending-seam tests (finding #0148): the da-capo close.

The bwv1054 movement closed on an ARBITRARY truncation (a bar boundary that fell
mid-Epilog in R5's replay, orphaning the P-cell octave-drop as a register cliff)
and a THIN 2-bar engine turn in a low register. The fix (design bwv1054_genre.md
S6): the model PINS the grand 3-bar `cadenza_grande` close, whose span lands the
da-capo truncation on a clean Epilog cell seam, and the replay drops whole
trailing cells instead of clipping a note-tail.

E004/E007: every positive check pairs with a fixture the same predicate rejects.
"""

from fractions import Fraction

import pytest

from cadence.cadence_policy import load_policy, realise
from common.constants import CADENCE_POLICY_PATH, CADENCE_TEMPLATES_PATH
from common.domain import CadenceSpec, Note
from driver import compose
from grammar.replay import truncated_at
from grammar.figures.ritornello.ritornello_model import _FINAL_CLOSE_TEMPLATE, _truncation_seam
from grammar.figures.ritornello.plan_builder import plan_movement

_HOME = "G"
_SEED = 42
_BAR = Fraction(1)  # 4/4, the ritornello's fixed metre

_RESULT = None


def _result():
    """Compose bwv1054 G/42 once (no files, no performance render) and cache it;
    every integration check reads the same rendered stream + plan."""
    global _RESULT
    if _RESULT is None:
        _RESULT = compose(
            {"genre": "bwv1054", "home_key": _HOME, "seed": _SEED},
            output_dir=None, humanise_profile=None, trace=False,
        )
    return _RESULT


def _plan():
    return plan_movement(seed=_SEED, home_key=_HOME, requested=None)


# --- technical, positive: the pinned grand close --------------------------


def check_final_close_is_the_pinned_grande() -> None:
    """The model pins the 3-bar grand descent, not the seed-drawn thin turn."""
    final: CadenceSpec = _result().plan.cadences[-1]
    assert final.template == _FINAL_CLOSE_TEMPLATE == "cadenza_grande", (
        f"final close is {final.template!r}, not the pinned grand descent"
    )
    assert final.bars == 3, f"the grand close spans {final.bars} bars, not 3"


def check_truncation_lands_on_a_limb_seam() -> None:
    """The truncation boundary is bar-aligned (a cell seam) and no earlier than
    R5's replayed start, so only R5's trailing Epilog cells are dropped."""
    plan = _plan()
    final = CadenceSpec(bar=plan.total_bars, cadence_type="PAC",
                        local_key=plan.home_key, suspension=None, bars=3,
                        octaves={}, template="cadenza_grande")
    shift: Fraction = (plan.dacapo_start_bar - 1) * _BAR
    boundary: Fraction = _truncation_seam(
        movement=plan, final=final, bar_length=_BAR, shift=shift,
    )
    assert boundary == (plan.total_bars - 3) * _BAR
    assert boundary % _BAR == 0, "boundary is not on a bar/cell seam"
    r5 = plan.a_segments[-1]
    r5_replay_start = (r5.start_bar - 1) * _BAR + shift
    assert boundary >= r5_replay_start, "boundary cuts an earlier segment"


def check_truncated_at_keeps_whole_cells() -> None:
    """A note entirely before the boundary is kept intact; a note at/after it is
    dropped; a note ending exactly on the boundary is kept (the seam is inclusive
    of what precedes it)."""
    boundary = Fraction(143)
    keep = Note(pitch=79, onset=Fraction(142) + Fraction(1, 16),
                duration=Fraction(1, 16), voice=0, degree=5)
    edge = Note(pitch=67, onset=boundary - Fraction(1, 4),
                duration=Fraction(1, 4), voice=0, degree=1)  # ends ON the seam
    drop = Note(pitch=60, onset=boundary, duration=Fraction(1, 2),
                voice=0, degree=4)
    out = truncated_at([keep, edge, drop], boundary=boundary)
    assert keep in out and edge in out and drop not in out
    assert all(n.onset + n.duration <= boundary for n in out)


# --- technical, negative: the falsifiable rejects (E007) -------------------


def check_truncated_at_rejects_a_mid_cell_cut() -> None:
    """A note straddling the boundary means the seam is NOT a cell boundary --
    the clip-a-tail defect #0148. truncated_at must refuse it, not clip."""
    straddler = Note(pitch=74, onset=Fraction(143) - Fraction(1, 2),
                     duration=_BAR, voice=0, degree=1)  # 142.5 -> 143.5
    with pytest.raises(AssertionError, match="split a note"):
        truncated_at([straddler], boundary=Fraction(143))


def check_truncation_seam_rejects_cutting_an_earlier_segment() -> None:
    """A close so long it would start before R5's replay would truncate an
    earlier segment's figure -- the seam helper must refuse it."""
    plan = _plan()
    over_long = CadenceSpec(bar=plan.total_bars, cadence_type="PAC",
                            local_key=plan.home_key, suspension=None,
                            bars=plan.total_bars, octaves={},
                            template="cadenza_grande")
    shift: Fraction = (plan.dacapo_start_bar - 1) * _BAR
    with pytest.raises(AssertionError, match="truncate an earlier segment"):
        _truncation_seam(movement=plan, final=over_long, bar_length=_BAR,
                         shift=shift)


def check_force_template_rejects_an_illegal_close() -> None:
    """A model may only pin a template the policy would itself draw for the
    slot/type/metre/mode. A half cadence is not a legal final PAC close."""
    policy = load_policy(CADENCE_POLICY_PATH)
    kw = dict(policy=policy, ctype="PAC", strength=5,
              tells=("cadential-trill",), metre=(4, 4), variant=0,
              templates_path=CADENCE_TEMPLATES_PATH, is_final=True,
              is_minor=False)
    assert realise(**kw, force_template="cadenza_grande") == "cadenza_grande"
    with pytest.raises(AssertionError, match="not a legal"):
        realise(**kw, force_template="half_cadence")


# --- musical: the grand descent + the vanished cliff ----------------------


def _is_grand_descent(degrees: list[int]) -> bool:
    """The grand close: a full stepwise descent from degree 6 down to the tonic
    (bwv1054_grammar.md S6). The thin turn (4-2-7-1) is not one."""
    return degrees == [6, 5, 4, 3, 2, 1]


def check_final_soprano_is_a_grand_descent_and_falsifiable() -> None:
    notes = _result().notes
    close = sorted((n for n in notes if n.voice == 0 and n.onset >= Fraction(143)),
                   key=lambda n: n.onset)
    degrees = [n.degree for n in close]
    assert _is_grand_descent(degrees), (
        f"final soprano {degrees} is not the 6-5-4-3-2-1 grand descent"
    )
    assert close[-1].duration == _BAR, "the tonic must land a full bar"
    # The thin do-ti-do turn (cadenza_finale, the pre-fix close) is rejected.
    assert not _is_grand_descent([4, 2, 7, 1]), (
        "the predicate accepted the thin turn -- it proves nothing (E007)"
    )


def _close_window_free_of_figuration(notes: list[Note]) -> bool:
    """The register cliff (finding #0148) was the P-cell's orphaned 16th
    octave-drop surviving INTO the close window. A clean close: no 16th-note
    figuration in the final-close bars -- only the cadence's broad notes."""
    return not any(
        n.onset >= Fraction(143) and n.duration < Fraction(1, 8)
        for n in notes
    )


def check_no_orphaned_figuration_cliff_and_falsifiable() -> None:
    notes = _result().notes
    assert _close_window_free_of_figuration(notes), (
        "16th figuration survived into the close window -- the #0148 cliff"
    )
    # The reject fixture: a lone 16th in the close window (the orphaned P-cell).
    cliff = notes + [Note(pitch=54, onset=Fraction(143), duration=Fraction(1, 16),
                          voice=0, degree=3)]
    assert not _close_window_free_of_figuration(cliff), (
        "the predicate accepted an orphaned 16th cliff -- it proves nothing (E007)"
    )


def check_epilog_runs_full_tilt_into_the_close() -> None:
    """The bar before the close (R5's replayed Y sigh-chain) runs full-tilt 16ths
    in the upper register -- the motor does NOT collapse before the grand close."""
    notes = _result().notes
    y_bar = [n for n in notes
             if n.voice == 0 and Fraction(142) <= n.onset < Fraction(143)]
    assert y_bar, "the pre-close bar renders no soprano"
    assert all(n.duration < Fraction(1, 4) for n in y_bar), (
        "the pre-close bar collapsed to slow notes instead of running figuration"
    )
    assert max(n.pitch for n in y_bar) >= 74, (
        "the pre-close bar never reaches the upper register (>= D5)"
    )
