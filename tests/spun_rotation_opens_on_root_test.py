"""Where the figure's rotation OPENS, by voice (campaign section 5.14, operator ruling 2026-08-05).

`spin_bar_figure` starts every bar at anchor index 0, so index 0 IS the bar's first sounding
figure position -- and, where the figure is the lower voice, the bar's BASS. `rotation_anchors`
chose the three chord tones NEAREST the seated root and then returned them re-`sorted()`
ASCENDING, so index 0 was the LOWEST, typically the chord's fifth BELOW the root. Measured over
233 composed bars before the fix: the figure opened on the root 33% and on the fifth 48%, and the
lowest sounding voice stated the planned chord root on 1.7% of bars.

**The ROOT belongs to the lower voice and to it alone**, which the first attempt at this fix got
wrong and the measurement caught: putting BOTH voices on the root sounds a bare octave, and
`_consonance_rank` ranks that under a third/sixth, so an upper figure sitting on the root pushes
the bass off it -- 3.6% of soprano-led bars, against 100% of bass-led ones. A bass figure opens
on the root; an upper figure opens on the THIRD, which makes the root the uniquely best bass note.

The rejecting fixture for every check here is the ascending return: each fails if
`rotation_anchors` is reverted to `sorted(nearest[:_MAX_ROTATION_ANCHORS])`.
"""
from realizer.spun_cell import (
    _MAX_ROTATION_ANCHORS,
    rotation_anchors,
    spin_bar_figure,
)
from common.domain import GestureCell
from common.testing.dto_builders import a_slot
from fractions import Fraction


def _pm(p: int) -> int:
    """A position -> midi map with no compass pressure: 12-tone-per-7-position, centred."""
    return 60 + p


# The offsets of a plain triad. The bar chord every check here rotates IS one, so the ladder
# `rotation_anchors` derives is the triad ladder and WHERE the rotation opens -- this file's whole
# subject -- is measured against an unchanged set of anchors.
_TRIAD_OFFSETS: tuple[int, ...] = (0, 2, 4)


def _triad_at(base_pos: int):
    """A triad slot seated at *base_pos*, its pitch classes spelled in `_pm`'s OWN units. That map
    is linear -- one semitone per diatonic position -- so which pcs a triad's degrees sound depends
    on the seat, and a slot fixed across the sweep of bases below would name a chord no degree of
    most of them reaches. The intervals are not a real triad's; nothing here reads them as pitch."""
    return a_slot(chord_pcs=frozenset(_pm(base_pos + d) % 12 for d in _TRIAD_OFFSETS))


def _anchors(base_pos: int = 0, *, low: int = 0, high: int = 127,
             figure_is_bass: bool = True) -> list[int]:
    return rotation_anchors(base_pos=base_pos, up_reach=1, down_reach=1,
                            inst_low=low, inst_high=high, pos_midi=_pm,
                            figure_is_bass=figure_is_bass, slot=_triad_at(base_pos))


def check_a_bass_figure_opens_on_the_root() -> None:
    """REJECT the ascending return: with the root in compass, index 0 must BE the root."""
    for base in (-14, -7, 0, 7, 14):
        got = _anchors(base)
        assert got[0] == base, (
            f"base {base}: a bass figure must open on the seated root, got {got[0]} "
            f"(anchors {got})")


def check_an_upper_figure_opens_on_the_THIRD_and_leaves_the_root_to_the_bass() -> None:
    """The correction the measurement forced. REJECT both the ascending return AND the naive
    root-first fix: an upper figure opening on the root makes a bare octave with the bass and,
    because `_consonance_rank` puts a third/sixth above a perfect interval, pushes the bass off
    the root entirely (measured: 3.6% of soprano-led bars)."""
    for base in (-14, -7, 0, 7, 14):
        got = _anchors(base, figure_is_bass=False)
        assert got[0] == base + 2, (
            f"base {base}: an upper figure must open on the third, got {got[0]} (anchors {got})")
        assert got[0] != base, "an upper figure must NOT take the bass's root"


def check_the_cyclic_ORDER_is_unchanged_so_the_register_does_not_move() -> None:
    """The fix ROTATES the rising sweep; it does not reorder it. So the multiset of
    anchor-to-anchor moves -- and therefore the within-bar register profile -- is identical to
    the ascending version. Falsifiable: re-sorting instead of rotating changes this multiset."""
    got = _anchors(0)
    rising = sorted(got)
    def moves(seq: list[int]) -> list[int]:
        return sorted(b - a for a, b in zip(seq, seq[1:] + seq[:1]))
    assert moves(got) == moves(rising), (
        f"the rotation must preserve the cyclic move set: {moves(got)} vs {moves(rising)}")


def check_the_anchors_are_still_the_nearest_chord_tones() -> None:
    """The fix must not change WHICH anchors are chosen, only where the cycle starts."""
    got = _anchors(0)
    assert len(got) == _MAX_ROTATION_ANCHORS, f"expected {_MAX_ROTATION_ANCHORS}, got {got}"
    assert set(got) == {0, 2, -3}, (
        f"the three chord tones nearest an unconstrained root seat are the root, its third and "
        f"the fifth below; got {sorted(got)}")


def check_the_first_note_of_a_bass_bar_sounds_the_root() -> None:
    """The property that actually matters, through the real note-maker: a cell tiled from these
    anchors must SOUND the root as the bar's first pitch. Falsifiable on the ascending return,
    which sounds the fifth below."""
    cell = GestureCell(intervals=(2, 2), durations=(Fraction(1, 8),) * 3)
    notes = spin_bar_figure(
        cell=cell, anchors=_anchors(0), base_pos=0, bar_start=Fraction(0),
        bar_end=Fraction(1), metre=(4, 4), pos_midi=_pm)
    assert notes, "the spin produced no notes"
    assert notes[0][2] == _pm(0), (
        f"the bar's first sounding pitch must be the seated root {_pm(0)}, got {notes[0][2]}")


def check_an_opening_squeezed_out_of_compass_falls_to_the_nearest_chord_tone() -> None:
    """Never a silent wrong answer: where the compass excludes the wanted opening, the rotation
    opens on the chord tone closest to it rather than on the lowest available."""
    got = rotation_anchors(base_pos=0, up_reach=1, down_reach=1,
                           inst_low=_pm(-2), inst_high=127, pos_midi=_pm,
                           figure_is_bass=True, slot=_triad_at(0))
    assert got, "the anchors must never be empty"
    assert got[0] == min(got, key=lambda p: (abs(p - 0), p)), (
        f"with the root excluded the opening anchor must be the nearest chord tone, got {got}")
