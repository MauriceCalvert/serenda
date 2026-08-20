"""The held-pedal arpeggio is a root-inclusive compass ARCH, not a looping sawtooth.

`_arch_rung` is the load-bearing helper (a pure turn-skipping triangle over the rungs). The fixtures
FALSIFY the retired behaviour: over a wide bar the old period-`span_rungs` sawtooth cycled a short
chord-tone cell (`literal_repeat`, the reason 9/8 was retired from prelude_arch); the arch's period is
`2*span_rungs - 2`, which no engraveable bar (<= 18 notes) reaches 3 copies of. And the arch stays
osc-clean (no pitch two positions back) so it re-DETECTs `F.arpeggio`, not `F.osc_axis`.
"""
from __future__ import annotations

from realizer.realize_broken_chord import _arch_rung

# The widest engraveable pedal bar: 9/8 at the 1/16 floor = 18 notes.
_WIDEST_BAR_NOTES = 18
# A root-inclusive triad tiles 3 rungs/octave; the arch spans 2 octaves -> span_rungs 6, top 5.
_TRIAD_TOP = 5


def _seq(top: int, lead_down: bool, n: int) -> list[int]:
    return [_arch_rung(i, top, lead_down) for i in range(n)]


class CheckArchIsOscClean:
    def check_no_rung_recurs_two_positions_back(self) -> None:
        """The osc_mask the broken_chord contract forbids (`toks[i] == toks[i+2]`): the turn-skip at
        each end guarantees it for a run far longer than any bar, on every ladder and lead direction."""
        for top in (3, _TRIAD_TOP, 7):
            for lead_down in (False, True):
                seq = _seq(top, lead_down, 4 * top + 5)
                bad = [i for i in range(len(seq) - 2) if seq[i] == seq[i + 2]]
                assert not bad, f"two-back repeat (top={top}, lead_down={lead_down}) at {bad}: {seq}"

    def check_every_step_is_at_least_one_rung(self) -> None:
        """No adjacent repeat (a 0-rung 'step' would be a repeated pitch < the leap floor)."""
        for top in (3, _TRIAD_TOP, 7):
            for lead_down in (False, True):
                seq = _seq(top, lead_down, 4 * top + 5)
                assert all(a != b for a, b in zip(seq, seq[1:])), (top, lead_down, seq)


class CheckArchDoesNotLoop:
    def check_no_short_cell_repeats_three_times_in_the_widest_bar(self) -> None:
        """FALSIFIES the sawtooth. A 3x literal repeat needs a period <= n//3; over the widest bar
        (18 notes) that is <= 6, and the arch's period is 8, so no cell of period 2..6 recurs 3x --
        where the retired period-4 sawtooth cycled its 4-note cell ~4x (the `literal_repeat` fault)."""
        for lead_down in (False, True):
            seq = _seq(_TRIAD_TOP, lead_down, _WIDEST_BAR_NOTES)
            for p in range(2, _WIDEST_BAR_NOTES // 3 + 1):
                for start in range(len(seq) - 3 * p + 1):
                    cell = seq[start:start + p]
                    reps = 1
                    while seq[start + reps * p: start + (reps + 1) * p] == cell:
                        reps += 1
                    assert reps < 3, f"period {p} cell {cell} repeats {reps}x (lead_down={lead_down}): {seq}"

    def check_the_retired_sawtooth_WOULD_have_looped(self) -> None:
        """The NEG control: the old `(notes_before + k) % span_rungs` sawtooth on a root-EXCLUDED
        triad (span_rungs 4) cycles its 4-cell 4x in an 18-note bar -- the fault the arch removes."""
        sawtooth = [(i % 4) for i in range(_WIDEST_BAR_NOTES)]
        cell = sawtooth[0:4]
        reps = sum(1 for j in range(0, _WIDEST_BAR_NOTES, 4) if sawtooth[j:j + 4] == cell)
        assert reps >= 3, "the retired sawtooth must loop -- else the fixture is not testing the fix"


class CheckArchStatesTheRoot:
    def check_the_arch_reaches_rung_zero_the_root(self) -> None:
        """The arch descends to rung 0 -- the (root-inclusive) root -- so the figure states the full
        triad rather than the bare 3rd/5th, whichever end it leads from."""
        assert 0 in _seq(_TRIAD_TOP, False, _WIDEST_BAR_NOTES)
        assert 0 in _seq(_TRIAD_TOP, True, _WIDEST_BAR_NOTES)

    def check_the_arch_reaches_the_summit(self) -> None:
        """...and climbs to the reserved summit (rung `top`), so it spans the full compass."""
        assert _TRIAD_TOP in _seq(_TRIAD_TOP, False, _WIDEST_BAR_NOTES)
        assert _TRIAD_TOP in _seq(_TRIAD_TOP, True, _WIDEST_BAR_NOTES)
