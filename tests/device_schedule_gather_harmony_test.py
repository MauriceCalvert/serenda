"""The gather's chromatic-arc harmony: the arpeggio SUMMIT tracing 4 -> #4 -> 5 into a cadential
apex (#0207).

Over the held dominant pedal the arpeggio's summit (its highest chord tone) is the melodic arc the
ear tracks. These check that the three authored chords put degree 4, then the raised #4, then degree
5 on that summit; that the #4 is a DECLARED raise (so it spells and is warranted); and that
``apply_gather_arc_harmony`` rewrites the gather bars and NOTHING else -- a slot outside the gather
span must be byte-identical, or the override would corrupt the surrounding harmony.
"""
from fractions import Fraction

from common.domain import HarmonicGrid, HarmonicSlot
from composition_model.device_schedule_gather_harmony import (
    _arc_chord,
    _arc_kinds,
    apply_gather_arc_harmony,
)
from theory.grid_harmony import natural_scale_pcs

_PC: int = 12


def _summit_pc(*, chord_pcs, root_pc: int) -> int:
    """The chord's summit pitch class -- the tone with the greatest interval above the root, which is
    the top of the (root-inclusive) arpeggio ladder (realize_broken_chord)."""
    return (root_pc + max((p - root_pc) % _PC for p in chord_pcs)) % _PC


def check_arc_summits_trace_four_sharp_four_five_in_a_minor():
    """A minor: degree 4 = D(2), #4 = D#(3), degree 5 = E(4). The three summits are exactly that
    chromatic line."""
    scale = natural_scale_pcs(key="Am")           # [A,B,C,D,E,F,G] pcs
    d, e = scale[3], scale[4]                      # degree 4 (D=2), degree 5 (E=4)
    v7_pcs, v7_root, _f, _n = _arc_chord(kind="V7", home_key="Am")
    sp4_pcs, sp4_root, _f2, _n2 = _arc_chord(kind="V7#4", home_key="Am")
    tonic_pcs, tonic_root, _f3, _n3 = _arc_chord(kind="tonic", home_key="Am")
    assert _summit_pc(chord_pcs=v7_pcs, root_pc=v7_root) == d, "V7 summit is degree 4 (D)"
    assert _summit_pc(chord_pcs=sp4_pcs, root_pc=sp4_root) == (d + 1) % _PC, (
        "the #4 summit is D raised a semitone (D#)")
    assert _summit_pc(chord_pcs=tonic_pcs, root_pc=tonic_root) == e, "the apex summit is degree 5 (E)"


def check_the_sharp_four_is_the_dominant_seventh_raised():
    """The #4 chord is the dominant seventh with its seventh (degree 4) raised -- so it shares the
    V7's root and pcs but for that one chromatic tone, which is what makes the summit STEP by a
    semitone rather than leap to a new chord."""
    v7_pcs, v7_root, _f, _n = _arc_chord(kind="V7", home_key="Am")
    sp4_pcs, sp4_root, _f2, _n2 = _arc_chord(kind="V7#4", home_key="Am")
    assert sp4_root == v7_root, "the #4 keeps the dominant root"
    d_pc = natural_scale_pcs(key="Am")[3]         # degree 4 = the seventh
    assert (v7_pcs - sp4_pcs) == frozenset({d_pc}), "only the seventh differs"
    assert ((d_pc + 1) % _PC) in sp4_pcs, "the raised seventh (D#) is present"


def check_apply_overrides_only_the_gather_bars():
    """A five-bar grid, gather on bars 2-4: bars 1 and 5 must be byte-identical after the override,
    and bars 2-4 carry the arc chords with the #4's declared raise."""
    bl = Fraction(1, 2)                            # 2/4
    plain = [
        HarmonicSlot(
            start=(b - 1) * bl, end=b * bl, local_key="Am", function="T", numeral="i",
            root_pc=9, chord_pcs=frozenset({9, 0, 4}), raised_natural_pcs=frozenset(),
            is_dominant_prep=False,
        )
        for b in range(1, 6)
    ]
    grid = HarmonicGrid(slots=tuple(plain))
    out = apply_gather_arc_harmony(grid=grid, gather=(2, 3), home_key="Am", bar_length=bl)
    assert out.slots[0] == plain[0], "bar 1 (before the gather) is untouched"
    assert out.slots[4] == plain[4], "bar 5 (after the gather) is untouched"
    # bar 3 is the #4 spike: its raised set names the natural D (pc 2).
    assert 2 in out.slots[2].raised_natural_pcs, "the #4 bar declares D raised (spelled D#)"
    assert 3 in out.slots[2].chord_pcs, "the #4 bar sounds D# (pc 3)"
    # No gather -> the grid is returned unchanged.
    assert apply_gather_arc_harmony(
        grid=grid, gather=None, home_key="Am", bar_length=bl) is grid


def check_two_bar_gather_states_a_plain_rise_no_spike():
    """Two bars have no room for the spike -- a plain 4 -> 5; three bars put the #4 penultimate."""
    assert _arc_kinds(bars=2) == ["V7", "tonic"]
    assert _arc_kinds(bars=3) == ["V7", "V7#4", "tonic"]
    assert _arc_kinds(bars=4) == ["V7", "V7", "V7#4", "tonic"]
