"""The accompanied canon's bass PLAN (canon.canon_bass_plan, design section 11.1): the functional
progression and the alternating motivic/running grid. Pure -- no solve, no compose."""

from fractions import Fraction

from canon.canon_bass_plan import mixed_grid, progression, triad
from register.skeleton import key_pos_midi
from weave.weave_line import WeaveLine

# A 1-bar hand subject (degrees/pitch_levels consistent from the opening degree 1).
_SUBJECT = WeaveLine(degrees=(1, 2, 3, 1), durations=(Fraction(1, 4),) * 4,
                     pitch_levels=(0, 1, 2, 0), name="S")


def check_triad_is_the_diatonic_third_stack():
    assert triad(1) == frozenset({1, 3, 5})
    assert triad(5) == frozenset({5, 7, 2})   # V: G B D over a C scale
    assert triad(2) == frozenset({2, 4, 6})


def check_progression_opens_and_closes_on_the_home_tonic():
    prog = progression(seed=1000, home_key="C", total_bars=12)
    assert len(prog) == 12
    assert prog[0] == 1 and prog[-1] == 1        # the journey opens and closes on I
    assert all(1 <= d <= 7 for d in prog)


def check_mixed_grid_alternates_motivic_and_running():
    pm = key_pos_midi("C")
    onsets, durs, figs = mixed_grid(
        subject=_SUBJECT, prog=[1] * 8, span_start=Fraction(0), body_end=Fraction(8),
        bar_length=Fraction(1), bass_base0=14, pm=pm, seed=1000)
    assert len(onsets) == len(durs) == len(figs)
    # motivic notes carry a figure target (an int); running notes carry None -- BOTH present.
    assert any(f is not None for f in figs), "no motivic statement in the alternating grid"
    assert any(f is None for f in figs), "no free running span in the alternating grid"
    # the first unit is motivic: it opens with the subject's own rhythm (four sixteenths).
    assert durs[:4] == [Fraction(1, 4)] * 4
    assert figs[0] == 0                          # the subject opens on the chord (I) root


def check_mixed_grid_stays_within_the_body():
    pm = key_pos_midi("C")
    onsets, durs, _ = mixed_grid(
        subject=_SUBJECT, prog=[1] * 6, span_start=Fraction(2), body_end=Fraction(6),
        bar_length=Fraction(1), bass_base0=14, pm=pm, seed=42)
    assert onsets[0] == Fraction(2)
    assert all(o + d <= Fraction(6) for o, d in zip(onsets, durs)), "a bass note ran past the body"
