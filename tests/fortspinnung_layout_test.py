"""Fortspinnung LAYOUT -- the pure phase/wheel geometry, no compose.

Split from `fortspinnung_form_test.py` under M008 (#0176), along the same seam as
the source: `fortspinnung.py` became model + layout + reseat, and its battery follows.

Every check here is arithmetic over spans, so the whole file runs in milliseconds; the
compose-backed checks that used to sit beside them are in `fortspinnung_form_test.py`.
"""
import random

import pytest

from common.constants import BASS_IDIOM_DEFAULT, BASS_IDIOM_PEDAL_LEAP
from composition_model.fortspinnung_layout import (
    _MAX_SWAP_BARS, _swap_roles, _wheel_placements,
    _wheel_progression, _wheel_spans, phase_spans,
)
from planner.key_planner import key_at_bar

# The smallest body the phase-bank accepts: HEAD 4 + MIN_WHEEL 4.
_MIN_N: int = 4


def _RNG() -> random.Random:
    """A fixed planner stream. The wheel's roots are DRAWN now (campaign step 3), so each
    geometry check seeds its own and the spans stay reproducible. None of them asserts on the
    degrees, which is the point: the phase geometry is independent of the harmony that fills it."""
    return random.Random(1)


# --- pure planner-geometry checks (fast, no compose) ------------------------

def check_wheel_progression_ends_on_the_dominant():
    """The wheel is phase-aligned so its LAST bar stands on the dominant (5) -- it delivers
    V to the cadence and never presents the tonic as the terminal body bar (no premature
    resolution / double cadence, design 4.1). Falsifiable: plan_figuration_progression pins
    the last bar to the TONIC (degree 1), the very thing this variant must avoid."""
    for n in range(_MIN_N, 20):
        prog = _wheel_progression(
            wheel_start=5, bars=n, key_journey=[(1, "C")], rng=_RNG())
        assert len(prog) == n, (n, prog)
        assert prog[-1] == 5, (n, prog)          # delivers the dominant
        assert prog[-1] != 1                      # never a terminal tonic
def check_wheel_is_no_longer_one_unbroken_circle():
    """REPLACES `check_wheel_walks_the_descending_fifths_stations`, whose contract this rework
    deliberately deletes.

    That check asserted every wheel bar was one of the descending-fifths stations I IV vii iii
    vi ii V -- i.e. that the ENTIRE wheel was one circle chain. Measured against the corpus that
    is the defect, not the design: Bach's circle chains run a mean of 1.22 barlines, 60.9% of his
    movements contain none at all, and the LONGEST single chain anywhere in 1,221 movements is 6,
    so a wheel-length chain sits outside the whole corpus (harmonic_grammar_campaign rows A5/A6,
    re-measured on the beat-aligned column in section 5.22).

    The bound below is the longest SINGLE chain, so it is checked against the corpus's longest
    single chain. The retired justification cited 4.17, which is a per-piece MEAN -- a different
    quantity from what this asserts, and one that now reads 3.00. The bound itself is unchanged
    and was never derived from either number; section 5.22 records that it is undetermined.

    What the wheel must still do is unchanged and is asserted here: fill its bars and deliver the
    dominant. What it must no longer do is run a single sequence to get there. Falsifiable both
    ways -- a regression to the tiled stations makes the run-length assert fail, and a walk that
    stopped delivering V fails the sibling check above."""
    prog = _wheel_progression(
        wheel_start=5, bars=24, key_journey=[(1, "C")], rng=_RNG())
    assert len(prog) == 24, prog
    longest = best = 0
    for a, b in zip(prog, prog[1:]):
        best = best + 1 if (b - a) % 7 == 3 else 0     # a diatonic fourth up = the circle step
        longest = max(longest, best)
    assert longest <= 4, (
        f"the wheel still runs a {longest}-barline circle chain: {prog}. Bach's longest single "
        f"chain anywhere in 1,221 movements is 6, and 99.4% of movements top out at 5.")
def check_phase_budget_enforced():
    """A body too short for HEAD (4) + a real WHEEL (>= 4) is a hard error, not a silent
    squeeze of the wheel to nothing. Falsifiable: proves the budget assert bites (a 6-bar
    body leaves only 2 wheel bars)."""
    with pytest.raises(AssertionError, match="wheel"):
        phase_spans(home_key="C", body_end=6, key_journey=[(1, "C")], content_rng=_RNG())
# --- pure spanning-geometry checks (fortspinnung_rework.md) ---------------

def check_wheel_spans_are_key_aligned():
    """Each WHEEL span sounds in ONE local key: its from_key == key_at_bar(journey,
    start_bar) for EVERY bar it covers, so no span straddles a key boundary and the figure's
    scale agrees with the modulating grid (fix 1). Falsifiable: a span spanning a key change
    carries a from_key that disagrees with key_at_bar for part of its bars."""
    journey = [(1, "Am"), (13, "Em"), (28, "Am")]
    secs = _wheel_spans(
        wheel_start=5, body_end=33, key_journey=journey, bass_idiom=BASS_IDIOM_DEFAULT, content_rng=_RNG())
    assert {s.from_key for s in secs} == {"Am", "Em"}, [s.from_key for s in secs]
    for s in secs:
        bars_keys = {key_at_bar(key_journey=journey, bar=b)
                     for b in range(s.start_bar, s.start_bar + s.bars)}
        assert bars_keys == {s.from_key}, (s.start_bar, s.bars, s.from_key, bars_keys)
def check_wheel_splits_long_regions_for_carrier_swap():
    """A long single-key region is broken into spans no longer than _MAX_SWAP_BARS so the
    figure TRADES hands (the A1 echange-de-mains) instead of one 'same idiom' monolith. Both
    leads appear. Falsifiable: a 29-bar one-key wheel staying one soprano span (the old body)."""
    secs = _wheel_spans(
        wheel_start=5, body_end=33, key_journey=[(1, "Am")], bass_idiom=BASS_IDIOM_DEFAULT, content_rng=_RNG())
    assert len(secs) >= 5, len(secs)
    assert all(s.bars <= _MAX_SWAP_BARS for s in secs), [s.bars for s in secs]
    assert {s.lead_role for s in secs} == {"soprano", "bass"}, [s.lead_role for s in secs]
def check_pedal_leap_is_one_calm_interior_relief():
    """pedal_leap is DEMOTED to a single INTERIOR sustained-pedal relief (soprano-led = a calm
    pedal, not a leap); every other span rides the default active bass (fix 3). Falsifiable:
    pedal_leap riding all spans (the boring-follower audition), the relief on the terminal-V
    span, or a bass-led relief (a wide leap, not the calm eye of the storm)."""
    secs = _wheel_spans(
        wheel_start=5, body_end=33, key_journey=[(1, "Am")], bass_idiom=BASS_IDIOM_PEDAL_LEAP, content_rng=_RNG())
    relief = [s for s in secs if s.bass_idiom == BASS_IDIOM_PEDAL_LEAP]
    assert len(relief) == 1, [s.bass_idiom for s in secs]
    assert relief[0].lead_role == "soprano", relief[0]
    assert relief[0] is not secs[-1], "the relief must not be the terminal-V span"
    assert all(s.bass_idiom == BASS_IDIOM_DEFAULT for s in secs if s is not relief[0])
def check_bass_idiom_none_has_no_relief():
    """With bass_idiom 'none' every span rides the active bass -- no pedal_leap relief at all
    (the interesting follower). Falsifiable: a relief appearing without the idiom on."""
    secs = _wheel_spans(
        wheel_start=5, body_end=33, key_journey=[(1, "Am")], bass_idiom=BASS_IDIOM_DEFAULT, content_rng=_RNG())
    assert all(s.bass_idiom == BASS_IDIOM_DEFAULT for s in secs), [s.bass_idiom for s in secs]
def check_swap_roles_hold_the_prior_lead_on_a_short_span():
    """A span shorter than the trade minimum holds the prior lead (a trade needs room, D005);
    a long span flips. Falsifiable: a blind per-index toggle would flip on the 1-bar span."""
    roles = _swap_roles([(5, 6, "Am"), (11, 1, "Am"), (12, 6, "Am")])
    assert roles == ["soprano", "soprano", "bass"], roles
def check_wheel_placements_tile_the_body_contiguously():
    """The span placements exactly tile [wheel_start, body_end] with no gap/overlap.
    Falsifiable: a split that drops or double-counts a bar."""
    placements = _wheel_placements(wheel_start=5, body_end=33, key_journey=[(1, "Am"), (13, "Em"), (28, "Am")])
    bar = 5
    for start, bars, _k in placements:
        assert start == bar, (start, bar)
        bar += bars
    assert bar == 34, bar
