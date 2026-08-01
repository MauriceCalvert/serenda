"""Falsifiable tests for the spun seam carry (finding 0177): the held support's D013 veto
must see the vertical pair that STRADDLES a bar line / span seam, not only the pair inside
one bar.

The carry record and the seeded veto are unit-tested directly (pure, fast); the piece-level
invariant goes through compose on the seed/key combinations the finding measured. Each test
carries its own REJECT fixture -- the un-seeded reading, which must still produce the fault.
"""
from fractions import Fraction

import pytest

from common.constants import PARALLEL_SEAM_TAIL_NOTES
from common.domain import FigurationSpec, GestureCell, Note
from driver import compose
from figuration.figuration_spun_carry import (
    EMPTY_SPUN_CARRY,
    SpunCarry,
    bar_spun_carry,
    next_spun_carry,
)
from figuration.figuration_spun_vertical import _first_parallel_free

_Q: Fraction = Fraction(1, 4)


def _note(pitch: int, onset: Fraction, voice: int = 0) -> Note:
    return Note(pitch=pitch, onset=onset, duration=_Q, voice=voice, degree=1)


# --- the carry record ---------------------------------------------------------------------

def check_empty_carry_hands_every_voice_an_empty_tail():
    """No predecessor -> both tails empty, so a seeded veto degenerates to the within-bar read."""
    assert EMPTY_SPUN_CARRY.tail(voice=0) == ()
    assert EMPTY_SPUN_CARRY.tail(voice=1) == ()


def check_carry_rejects_a_voice_it_does_not_hold():
    """The spun texture is two-voice; asking for a third voice is a caller bug, not an empty
    tail. Falsifiable: a silent () would let a three-voice caller believe it was vetoed."""
    with pytest.raises(AssertionError, match="spun seam carry has no voice 2"):
        EMPTY_SPUN_CARRY.tail(voice=2)


def check_bar_carry_keeps_the_last_tail_notes_per_voice():
    """A bar's carry is its CLOSING notes, one tail per voice index, capped at the shared seam
    width. Falsifiable: an opening-notes carry would hand the next bar the wrong pitches."""
    fig = [(Fraction(i, 4), _Q, 60 + i, 1) for i in range(6)]
    sup = [(Fraction(0), _Q, 48, 1), (Fraction(1, 2), _Q, 50, 1)]
    carry: SpunCarry = bar_spun_carry(
        fig_notes=fig, fig_voice=0, sup_notes=sup, sup_voice=1)
    assert len(carry.tail(voice=0)) == PARALLEL_SEAM_TAIL_NOTES
    assert [n.pitch for n in carry.tail(voice=0)] == [62, 63, 64, 65]
    assert [n.pitch for n in carry.tail(voice=1)] == [48, 50]


def check_bar_carry_rejects_one_voice_carrying_both_lines():
    """The figure and its second voice must be different voices (L004). Falsifiable: a shared
    index would silently overwrite one tail with the other."""
    with pytest.raises(AssertionError, match="share voice index"):
        bar_spun_carry(fig_notes=[], fig_voice=0, sup_notes=[], sup_voice=0)


def _spec(*, spun: bool, elaborate: bool) -> FigurationSpec:
    cell = GestureCell(intervals=(1, -1), durations=(Fraction(1, 16), Fraction(1, 16)))
    return FigurationSpec(
        start_bar=1, bars=1, from_key="C", lead_voice=0, progression=(1,),
        figure_family="spun_gesture", lead_role="soprano",
        spun_cell=cell if spun else None, elaborate=elaborate)


def check_span_carry_is_empty_off_the_spun_elaborate_path():
    """A span that spins no cell (the head intro, a pedal block), or is not an ``elaborate``
    device_schedule span, carries NOTHING: its lines are not the spun figure/support pair, and a
    non-elaborate genre must stay byte-identical. Falsifiable: the spun elaborate span carries."""
    notes = [_note(72, Fraction(0), voice=0), _note(48, Fraction(0), voice=1)]
    assert next_spun_carry(notes=notes, spec=_spec(spun=False, elaborate=True)).tail(voice=0) == ()
    assert next_spun_carry(notes=notes, spec=_spec(spun=True, elaborate=False)).tail(voice=0) == ()
    carried = next_spun_carry(notes=notes, spec=_spec(spun=True, elaborate=True))
    assert [n.pitch for n in carried.tail(voice=0)] == [72]
    assert [n.pitch for n in carried.tail(voice=1)] == [48]


# --- the seeded veto ----------------------------------------------------------------------

def _seam_case() -> dict:
    """A figure rising 67 -> 69 over a support that would rise 48 -> 50: two perfect fifths in
    similar motion, ONE BAR apart. Position space is identity here (pos_midi = identity), so the
    ranked candidates are read as MIDI directly: 50 parallels, 53 (a third) does not."""
    return dict(
        ranked=[50, 53], onset=_Q, dur=_Q, prev_notes=[],
        fig_objs=[_note(67, Fraction(0)), _note(69, _Q)],
        pos_midi=lambda p: p,
    )


def check_seeded_veto_rejects_the_cross_bar_parallel():
    """Given the previous bar's closing support note, the veto sees the straddling pair and
    refuses the paralleling candidate, taking the next ranked one."""
    assert _first_parallel_free(seed_objs=(_note(48, Fraction(0), voice=1),), **_seam_case()) == 53


def check_unseeded_veto_still_takes_the_parallel():
    """The REJECT fixture: without the carry the detector never sees a second vertical, so the
    paralleling candidate is taken -- exactly the blind spot finding 0177 measured. If this ever
    passes, the test above proves nothing."""
    assert _first_parallel_free(seed_objs=(), **_seam_case()) == 50


# --- the piece-level gate -----------------------------------------------------------------

@pytest.mark.parametrize("seed,key", [(777, "C"), (777, "D")])
def check_no_cross_bar_parallel_in_a_held_support_span(seed: int, key: str):
    """The cross-bar parallels the SEEDING reaches are gone. Both sat one BAR apart INSIDE a
    spun_suspension span, where a span-seam-only veto would have caught neither. Falsifiable:
    these exact combinations produced `parallel fifths 319/16->20` before the seeding.

    The other measured 2026-07-31 combinations are NOT this defect and are deliberately not
    gated here (their root causes are named in finding 0177's re-measurement): 42/Am and 42/Em
    are created by the grid SPELLER after the veto runs (raw 72/54 is a tritone, spelled 73/54
    is a fifth -- the #0008 seam convention makes the checker the last word on the spelled
    surface, so no pre-spelling veto can see them); 2024/Am has only two support candidates
    left by the clear/compass filter and BOTH parallel, so the veto correctly reports that
    nothing clean exists (a draw-time feasibility problem, L021); 2024/D sits at the
    figuration -> cadence seam, outside the spun engine altogether."""
    r = compose(brief_dict={"genre": "prelude_fortspinnung", "seed": seed, "home_key": key},
                output_dir=None, total_bars=30, trace=False, humanise_profile=None)
    bad = [f for f in r.faults if f.kind == "parallel_perfect"]
    assert not bad, f"seed {seed}/{key}: {[f.detail for f in bad]}"
