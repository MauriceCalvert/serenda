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
the bass off it -- 3.6% of soprano-led bars, against 100% of bass-led ones. A figure on the
foundation part opens on the root; any other figure opens on the THIRD, which makes the root the uniquely best
bass note.

Since the parts core's K5 the opening is a FUNCTION question (nvoice_parts.md S5.2, S13/S18; S10.6 item 56): the
old `figure_is_bass` spelled two facts as one, and it is split into the opening's `runner_is_foundation` (the runner
is the formation's foundation part: `figure_opening_offset`, `rotation_anchors`, read off the formation by
`spun_gesture._span_frame`) and the weave's `figure_below` (a SIDE, spun_weave_test's). The split's must-rejects: a
frame whose texture puts the foundation runner on the other side keeps its root opening (the function, not the
side), and a scoring with no formation is refused.

The rejecting fixture for every rotation check here is the ascending return: each fails if
`rotation_anchors` is reverted to `sorted(nearest[:_MAX_ROTATION_ANCHORS])`.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from realizer.spun_cell import (
    _MAX_ROTATION_ANCHORS,
    figure_opening_offset,
    rotation_anchors,
    spin_bar_figure,
)
from common.domain import FigurationSpec, GestureCell
from common.domain import Scoring
from common.testing.dto_builders import a_figuration_spec, a_scoring, a_slot, a_textured
from common.testing.scoring_builders import a_keyboard_scoring
from realizer.spun_gesture import _span_frame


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
             runner_is_foundation: bool = True) -> list[int]:
    return rotation_anchors(base_pos=base_pos, up_reach=1, down_reach=1,
                            inst_low=low, inst_high=high, pos_midi=_pm,
                            opening_offset=figure_opening_offset(runner_is_foundation=runner_is_foundation),
                            slot=_triad_at(base_pos))


def check_the_opening_offset_is_the_root_on_the_foundation_and_the_third_elsewhere() -> None:
    """The ONE source both ladders read, by hand: the diatonic offset 0 (the root) where the runner is the
    formation's foundation part, 2 (the third) for any other runner, and the root wherever `opens_on_root` forces it
    (the leaping bass's idiom)."""
    assert figure_opening_offset(runner_is_foundation=True) == 0
    assert figure_opening_offset(runner_is_foundation=False) == 2
    assert figure_opening_offset(runner_is_foundation=False, opens_on_root=True) == 0
    assert figure_opening_offset(runner_is_foundation=True, opens_on_root=True) == 0


def check_a_foundation_figure_opens_on_the_root() -> None:
    """REJECT the ascending return: with the root in compass, index 0 must BE the root."""
    for base in (-14, -7, 0, 7, 14):
        got = _anchors(base)
        assert got[0] == base, (
            f"base {base}: a figure on the foundation must open on the seated root, got {got[0]} "
            f"(anchors {got})")


def check_an_upper_figure_opens_on_the_THIRD_and_leaves_the_root_to_the_bass() -> None:
    """The correction the measurement forced. REJECT both the ascending return AND the naive
    root-first fix: an upper figure opening on the root makes a bare octave with the bass and,
    because `_consonance_rank` puts a third/sixth above a perfect interval, pushes the bass off
    the root entirely (measured: 3.6% of soprano-led bars)."""
    for base in (-14, -7, 0, 7, 14):
        got = _anchors(base, runner_is_foundation=False)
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
                           opening_offset=figure_opening_offset(runner_is_foundation=True), slot=_triad_at(0))
    assert got, "the anchors must never be empty"
    assert got[0] == min(got, key=lambda p: (abs(p - 0), p)), (
        f"with the root excluded the opening anchor must be the nearest chord tone, got {got}")


# ---- the split (K5): the frame reads the opening off the formation's function, never the texture's side ----------

_CELL = GestureCell(intervals=(1, 1), durations=(Fraction(1, 4),) * 3)


def _stamped(*, lead_part: int, scoring: Scoring) -> FigurationSpec:
    """One spun bar run by *lead_part*, its texture planned as the texture plan stamps it on *scoring*."""
    return a_textured(spec=replace(a_figuration_spec(bars=1, lead_part=lead_part), spun_cell=_CELL,
                                   figure_family="spun_gesture"), scoring=scoring)


@pytest.mark.parametrize("voices, lead_part, foundation", [(2, 0, False), (2, 1, True), (3, 0, False),
                                                           (3, 2, True)])
def check_the_frame_opens_on_the_root_iff_the_runner_is_the_foundation(voices: int, lead_part: int,
                                                                       foundation: bool) -> None:
    """Whatever side the texture stamps: the keyboard's foundation (its last part) opens on the root, and so does it
    stamped ABOVE its principal (a side no shipped formation gives it, so only the function can decide); any other
    runner, stamped either way, opens on the third. Falsifiable against a frame that read the side."""
    scoring = a_keyboard_scoring(voice_count=voices)
    spec = _stamped(lead_part=lead_part, scoring=scoring)
    for above in (True, False):
        flipped = replace(spec, texture=replace(spec.texture, runner_above=above))
        frame = _span_frame(spec=flipped, scoring=scoring, metre=(4, 4), opens_on_root=False, second_voice=None)
        assert frame.runner_is_foundation is foundation, (voices, lead_part, above)


def check_a_frame_over_a_scoring_with_no_formation_is_refused() -> None:
    """Must-reject: the foundation is the formation's, so a scoring carrying none cannot say where the figure opens."""
    spec = _stamped(lead_part=0, scoring=a_scoring())
    with pytest.raises(AssertionError, match="this scoring carries no formation"):
        _span_frame(spec=spec, scoring=a_scoring(), metre=(4, 4), opens_on_root=False, second_voice=None)
