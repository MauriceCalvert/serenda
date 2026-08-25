"""A locked parallel-6th span opens its figure on the ROOT so the pair spells a first-inversion
6th and the root sounds (#0329) -- but BOUNDED BY PLAYABILITY: where the compass-forced root is
too far from the previous bar's figure close, the root-opening would exceed the instrument's
physical leap, so the figure keeps the ordinary third-opening instead (`spun_gesture.
_bar_opens_on_root`).

The rejecting fixtures -- each FAILS a wrong gate:

  * `check_a_non_parallel_span_never_opens_on_root` fails a gate that opens on the root for an
    ordinary span (span_opens_on_root False) -- that is the bare-octave the third-opening forbids.
  * `check_the_first_spun_bar_opens_on_root` fails a gate that requires a predecessor: the piece's
    first spun bar has no prior close, so there is no leap to exceed and the root-opening stands.
  * `check_a_reachable_root_opens_on_root` fails a gate that drops the root-opening even when it is
    playable -- it would leave the root unstated for no reason.
  * `check_an_unreachable_root_keeps_the_third` fails a gate that ignores playability (always opens
    on the root) -- the finding-0329 regression: seed 1 b24's root at D4 against a b23 close of E6
    is 26 semitones, past the harpsichord's 24, and must fall back to the third.
"""
from realizer.spun_gesture import _bar_opens_on_root

# An identity position->MIDI stub: the gate only reads |pos_midi(fig_base) - prior_close|, so a
# monotonic map suffices and MIDI-like integers make the arithmetic legible.
_IDENTITY = lambda pos: pos          # noqa: E731 -- a one-line test stub, not production code
_MAX_LEAP = 24                       # the harpsichord's physical ceiling (semitones)


def check_a_non_parallel_span_never_opens_on_root() -> None:
    """span_opens_on_root False (every non-parallel family): the figure keeps its role opening,
    whatever the registers -- the gate must not manufacture a root-opening."""
    assert not _bar_opens_on_root(
        span_opens_on_root=False, fig_base=60, prior_fig_close=60,
        pos_midi=_IDENTITY, max_leap=_MAX_LEAP)


def check_the_first_spun_bar_opens_on_root() -> None:
    """No predecessor (prior_fig_close None): nothing to leap from, so the parallel root-opening
    stands."""
    assert _bar_opens_on_root(
        span_opens_on_root=True, fig_base=62, prior_fig_close=None,
        pos_midi=_IDENTITY, max_leap=_MAX_LEAP)


def check_a_reachable_root_opens_on_root() -> None:
    """A root a playable distance from the prior close (12 <= 24) opens on the root."""
    assert _bar_opens_on_root(
        span_opens_on_root=True, fig_base=62, prior_fig_close=74,
        pos_midi=_IDENTITY, max_leap=_MAX_LEAP)


def check_an_unreachable_root_keeps_the_third() -> None:
    """THE #0329 REGRESSION FIXTURE. A root 26 semitones below the prior close (seed 1 b24:
    D4=62 against E6=88) exceeds the 24 ceiling, so the figure keeps the third-opening."""
    assert not _bar_opens_on_root(
        span_opens_on_root=True, fig_base=62, prior_fig_close=88,
        pos_midi=_IDENTITY, max_leap=_MAX_LEAP)


def check_the_ceiling_is_inclusive() -> None:
    """Exactly at the ceiling (24) is playable -- the checker's `physical_leap` faults only ABOVE
    it, so the gate must admit the boundary."""
    assert _bar_opens_on_root(
        span_opens_on_root=True, fig_base=62, prior_fig_close=86,
        pos_midi=_IDENTITY, max_leap=_MAX_LEAP)
