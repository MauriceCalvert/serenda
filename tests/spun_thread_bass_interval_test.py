"""The thread bass's vertical terms are DIRECTION-FREE -- they must read the same interval
whichever side of the figure the walk line sits on.

`spun_thread` spans are carrier-swapped, so the walk line is below the figure on a soprano-led
span and above it on a bass-led one. Both vertical terms folded a SIGNED difference, which reads
those two cases differently: a bass-led fourth folded to 7 and escaped the fourth term, and a
bass-led fifth folded to 5 and was penalised in its place -- the term inverted for half the
family's spans. `_seam_imperfect` had the same defect, and it is the one term whose whole job is
keeping a perfect interval off a phase boundary.

Each check is built so the vertical term is the DECIDING key: the walk target is placed on the
offending candidate, so distance would choose it and only the interval term can refuse it. On the
signed fold every one of these fails.
"""
from common.constants import PIECE_PERFECT_SEMITONE_CLASSES
from common.domain_instrument import Instrument
from figuration.spun_thread_bass import _FOURTH_IC, _bass_pos

_FIG: int = 72                      # C5, the figure note the walk line sounds against


def _inst() -> Instrument:
    """A wide keyboard compass, so the candidate set is never trimmed by range."""
    return Instrument(name="harpsichord", sounding_low=21, sounding_high=108,
                      written_low=21, written_high=108, transposition=0, monophonic=False)


def _pick(*, pcs: set[int], walk_target: int, fig_is_upper: bool,
          seam_fig: "int | None" = None, root_pc: int = 0) -> int:
    """One strong-beat walk-line pitch. `walk_target` is the tie-break the interval terms must
    be able to OVERRULE -- put it on the bad candidate and the term is the only thing left."""
    return _bass_pos(
        pcs=frozenset(pcs), root_pc=root_pc, is_downbeat=False, fig_here=_FIG,
        fig_before=None, prev_bass=None, seam_fig=seam_fig, walk_target=walk_target,
        fig_is_upper=fig_is_upper, inst=_inst())


def check_a_bass_led_fourth_is_refused_like_a_soprano_led_one():
    """The inversion's first half. Walk line ABOVE the figure, with F5 (a fourth above C5) sitting
    exactly on the walk target and C6 an octave away. The signed fold read that fourth as class 7,
    left it unpenalised, and distance handed it the bar. Falsifiable: on the old code this returns
    77."""
    chosen = _pick(pcs={0, 5}, walk_target=77, fig_is_upper=False)
    assert abs(_FIG - chosen) % 12 != _FOURTH_IC, (
        f"a bass-led fourth was taken ({chosen} against figure {_FIG}) with an octave available")
    assert chosen == 84


def check_a_soprano_led_fourth_is_refused_the_same_way():
    """The CONTROL -- the direction the signed fold already handled, so this passes either way.
    It is here to pin what the two sides must agree ON, and to keep the pitch classes honest:
    the fourth BELOW C5 is G4 (pc 7), not F4, which is a fifth below. Getting that backwards is
    how a vacuous assertion sneaks in."""
    chosen = _pick(pcs={0, 7}, walk_target=67, fig_is_upper=True, root_pc=0)
    assert abs(_FIG - chosen) % 12 != _FOURTH_IC, f"a soprano-led fourth was taken ({chosen})"
    assert chosen == 60


def check_a_bass_led_fifth_is_not_penalised_as_though_it_were_a_fourth():
    """The inversion's second half, and the more damaging one: the signed fold scored a bass-led
    FIFTH as class 5 and spent the fourth penalty on it, pushing the walk line off a perfectly
    good fifth. Here G5 (a fifth above) sits on the target against a D5 second -- a real
    dissonance. The fifth must win. On the old code the fifth is penalised and D5 is returned."""
    chosen = _pick(pcs={2, 7}, walk_target=79, fig_is_upper=False, root_pc=7)
    assert chosen == 79, f"the fifth was refused in favour of {chosen}"


def check_the_seam_sees_a_perfect_interval_from_both_sides():
    """`_seam_imperfect` exists so a span boundary cannot be one end of a parallel perfect. A
    fifth at a BASS-LED seam folded to 5, which is not in the perfect set, so the term reported it
    as imperfect -- blind exactly where it mattered.

    NOT a regression witness, and measured rather than assumed: this check PASSES on the pre-fix
    code too, because the fourth term was inverted in the opposite direction and penalised the
    very fifth the seam term had stopped seeing. The two sign bugs masked each other here. It is
    kept as a standing guard on the invariant -- with one of them fixed, the other would have been
    exposed alone -- and the two checks above are the ones that fail on the old code."""
    for fig_is_upper, target, perfect in ((False, 79, 79), (True, 65, 65)):
        chosen = _pick(pcs={4, 7}, walk_target=target, fig_is_upper=fig_is_upper, seam_fig=_FIG)
        assert abs(_FIG - chosen) % 12 not in PIECE_PERFECT_SEMITONE_CLASSES, (
            f"the seam took a perfect interval ({abs(_FIG - chosen) % 12}) with "
            f"fig_is_upper={fig_is_upper}; an imperfect candidate was available")
        assert chosen != perfect
