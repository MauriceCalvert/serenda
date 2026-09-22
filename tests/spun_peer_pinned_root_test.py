"""The moving peer's PINNED downbeat states the ROOT whatever consonance it makes (#0415).

The anchor line (`planner.figure_anchor_line`) lets an upper figure open on the FIFTH. The root is
then a perfect fifth (or twelfth) below the figure, and the pinned key ranked consonance COLOUR
first -- every third and sixth over a perfect interval -- so the peer left the root in 88 of 88
such bars, for a non-chord sixth in 83. The key now ranks only a DISSONANCE above the root.

The rejecting fixture: `check_the_pinned_root_wins_under_a_figure_on_the_fifth` fails on the old
key `(cons, clear, root, ...)`, which ranks E and B (imperfect against G) over the root C.

C major; `key_pos_midi("C")` maps position 21 to C3 (48) and 35 to C5 (72).
"""
from common.constants import FIGURATION_SUPPORT_CLEARANCE
from realizer.spun_peer import _ranked_peer_positions
from register.skeleton import key_pos_midi

_PM = key_pos_midi("C")
_SEAT: int = 21          # C3, the peer's own register seat for a C chord
_DEGREES: int = 7


def _ranked(*, fig_pos: int, states_root: bool = True) -> list[int]:
    """The pinned downbeat's ranking under a one-note figure at *fig_pos*, clear line well above."""
    fig_midi: int = _PM(fig_pos)
    return _ranked_peer_positions(
        fig_midi=fig_midi, clear_midi=fig_midi, base_pos=_SEAT, fig_is_upper=True,
        prev_pos=_SEAT, fig_dir=0, is_strong=True, states_root=states_root,
        inst_low=0, inst_high=127, pos_midi=_PM)


def _is_root(pos: int) -> bool:
    return (pos - _SEAT) % _DEGREES == 0


def check_the_pinned_root_wins_under_a_figure_on_the_fifth() -> None:
    """THE REJECT FIXTURE. Figure on G5 (the fifth of C); every C in the band is a perfect fifth
    or twelfth below it. The pinned downbeat must still rank a C first, and the one nearest its
    own seat (the 2026-08-05 register key), clear of the figure by the ruled gap."""
    got = _ranked(fig_pos=39)
    assert _is_root(got[0]), f"a non-root ranked first under a fifth: {_PM(got[0])} ({got[:4]})"
    assert got[0] == _SEAT, f"the root nearest the seat must win, got {_PM(got[0])}"
    assert _PM(39) - _PM(got[0]) >= FIGURATION_SUPPORT_CLEARANCE


def check_the_pinned_root_still_wins_under_a_figure_on_the_third() -> None:
    """Under the ear-tuned third (E5) the root is imperfect against it and won before; it wins now."""
    got = _ranked(fig_pos=37)
    assert got[0] == _SEAT, f"the root must win under the third, got {_PM(got[0])}"


def check_a_dissonant_root_still_loses() -> None:
    """Only a DISSONANCE outranks the root. Figure on F5: every C is a fourth or eleventh below
    it, dissonant in two voices, so a consonant non-root must rank first."""
    got = _ranked(fig_pos=38)
    assert not _is_root(got[0]), f"a root a fourth under the figure ranked first: {got[:4]}"


def check_an_unpinned_strong_beat_is_untouched() -> None:
    """Off the pin nothing moves: under a figure on the fifth an unpinned strong beat still takes
    an imperfect consonance first, as it always did."""
    got = _ranked(fig_pos=39, states_root=False)
    assert (_PM(39) - _PM(got[0])) % 12 in (3, 4, 8, 9), (
        f"the unpinned strong beat lost its imperfect-consonance preference: {_PM(got[0])}")
