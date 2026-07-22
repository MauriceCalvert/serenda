"""Ritornello register-adaptation tests (finding #0153, E004/E007).

The genre's fixed register anchors overflow the harpsichord compass in keys away
from G/D: in A a solo peak lands a semitone over the ceiling, and the tutti-head
root anchors a whole register too low (its root falls exactly between octaves of
the target, and the tie broke low) right after a high spin -- an unplayable leap.
#0153 re-seats an out-of-compass chord tone onto the NEAREST in-compass chord
tone (`emit._seat_in_compass`) and lets the head anchor break that tie toward the
HIGHER octave (`root_pos(tie_high=True)`), so the sharp keys render in compass
and without the leap, while G/D -- which never overflow -- stay byte-identical.
Each positive check is paired with the fixture its rule must still handle (E007).
"""

from fractions import Fraction

import grammar.figures.ritornello.figure_registry  # noqa: F401 (registers the figures)
from common.domain import CadenceSpec, Note
from common.domain_harmony import HarmonicSlot
from grammar.emit import LH_COMPASS, RH_COMPASS, _seat_in_compass
from grammar.render_dispatch import render_segment
from grammar.figures.ritornello.grid_builder import build_grid
from grammar.figures.ritornello.plan_builder import plan_movement

_SEED = 42
# The piece checker's playability ceiling (piece_checker physical_leap): a melodic
# step wider than this many semitones is not a single hand's reach.
_PLAYABLE_LEAP_MAX = 24


def _body_notes(home_key: str) -> list[Note]:
    plan = plan_movement(seed=_SEED, home_key=home_key, requested=None)
    final = CadenceSpec(bar=plan.total_bars, cadence_type="PAC",
                        local_key=plan.home_key, suspension=None, bars=2,
                        octaves={})
    grid = build_grid(plan=plan, final_cadence=final)
    notes: list[Note] = []
    for seg in plan.a_segments + plan.b_segments:
        notes.extend(render_segment(seg=seg, grid=grid))
    return notes


def _g_major_tonic_slot() -> HarmonicSlot:
    """A bare G-major tonic slot (pcs G/B/D) for the unit checks."""
    return HarmonicSlot(
        start=Fraction(0), end=Fraction(1), local_key="G", function="T",
        numeral="I", root_pc=7, chord_pcs=frozenset({7, 11, 2}),
        raised_natural_pcs=frozenset(), is_dominant_prep=False,
    )


def check_sharp_keys_render_inside_the_compass() -> None:
    """Every note of the body in the sharp/flat keys that used to overflow sits
    inside its voice's compass (the re-seating did its job, #0153)."""
    for key in ("A", "E", "F"):
        for n in _body_notes(key):
            lo, hi = RH_COMPASS if n.voice == 0 else LH_COMPASS
            assert lo <= n.pitch <= hi, (
                f"{key}: voice {n.voice} pitch {n.pitch} outside [{lo}, {hi}]"
            )


def check_sharp_key_has_no_unplayable_leap() -> None:
    """A's upper voice no longer opens a >2-octave leap (the tutti head used to
    drop a register after a high spin)."""
    rh: list[Note] = sorted((n for n in _body_notes("A") if n.voice == 0),
                            key=lambda n: (n.onset, n.pitch))
    for a, b in zip(rh, rh[1:]):
        assert abs(b.pitch - a.pitch) <= _PLAYABLE_LEAP_MAX, (
            f"A: unplayable leap {a.pitch}->{b.pitch} "
            f"({abs(b.pitch - a.pitch)} semitones) at {b.onset}"
        )


def check_seat_reseats_out_of_compass_to_a_chord_tone_and_spares_in_range() -> None:
    """An out-of-compass chord tone is re-seated onto a chord tone INSIDE the
    compass; an in-range note is returned unchanged (E007 -- the rule must not
    move a note that already fits, which is what keeps G/D byte-identical)."""
    slot = _g_major_tonic_slot()
    lo, hi = RH_COMPASS
    seated: int = _seat_in_compass(midi=hi + 3, slot=slot, voice=0)
    assert lo <= seated <= hi and seated % 12 in slot.chord_pcs, seated
    in_range: int = next(p for p in range(hi, lo, -1) if p % 12 in slot.chord_pcs)
    assert _seat_in_compass(midi=in_range, slot=slot, voice=0) == in_range, (
        "an in-compass note was moved -- the seat is not a no-op in range (E007)"
    )
