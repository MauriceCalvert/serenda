"""The Rameau ``pedal_leap`` bass idiom (rameau_moto): the carrier-swap dialogue's
LOW voice takes a wide-leap arpeggio (heads.leaping_head) when it carries, and the
idle voice holds the pedal -- everything else (the high-voice head, the harmonic
tour, the timing, the register) is untouched. Two proofs, both falsifiable:

* the leap head, ridden by ride_figure over a triad, sweeps a chord-tone arpeggio
  spanning MORE than an octave -- and a discriminating control shows the ordinary
  stepwise template head does NOT (so the fixture cannot pass by accident);
* the idiom is strictly gated: composing the tower with ``bass_idiom="none"`` is
  byte-identical to the default, while ``"pedal_leap"`` genuinely rewrites the low
  carrier (the guard proof both ways).
"""

from fractions import Fraction

from composition_model.fortspinnung_plan import _plan, render_tower_notes
from figuration.fortspinnung.engine_library import load_register
from figuration.fortspinnung.figure import ride_figure
from figuration.fortspinnung.heads import HeadGesture, leaping_head
from figuration.fortspinnung.keys import Key

_REG = load_register("low")
_C_TRIAD = frozenset({0, 4, 7})
_ANCHOR = 67
_AM = Key(9, "minor")


def _head(*ivs: int) -> HeadGesture:
    return HeadGesture(name="fixture", notes=len(ivs) + 1, intervals_raw=ivs,
                       rhythm=(Fraction(1, 16),) * (len(ivs) + 1))


def _span(head: HeadGesture) -> int:
    mids = ride_figure(head, _C_TRIAD, _ANCHOR, _REG)[0]
    return max(mids) - min(mids)


def check_leaping_head_spans_wide() -> None:
    """The leap twin of a stepwise template sweeps chord tones spanning MORE than
    an octave; the template itself (a compact zigzag) stays inside an octave -- the
    difference is purely the ARCHING sign pattern leaping_head installs, not the
    rung reach (both step reg.leap_reach), which is exactly the mechanism."""
    template = _head(10, -10, 10, -10, 10, -10)   # a stepwise up/down zigzag
    leap = leaping_head(template, _REG)
    # The mechanism: same notes/rhythm, name suffixed, magnitudes forced to the
    # leap threshold, signs arched up-then-down.
    assert leap.notes == template.notes and leap.rhythm == template.rhythm
    assert leap.name == template.name + "_leap"
    assert all(abs(iv) == _REG.leap_threshold for iv in leap.intervals_raw)
    template_span, leap_span = _span(template), _span(leap)
    assert template_span <= 12, (
        f"the control stepwise template must stay inside an octave, spanned "
        f"{template_span} -- the fixture is not discriminating"
    )
    assert leap_span > 12, (
        f"the leaping head must sweep a chord-tone arpeggio wider than an octave, "
        f"spanned only {leap_span}"
    )


def check_pedal_leap_byte_identical_when_off() -> None:
    """The guard, both directions: ``bass_idiom="none"`` plans no leap head and
    renders byte-identically to the default; ``"pedal_leap"`` DOES plan one and
    genuinely rewrites the low carrier (so "none" is a proven no-op, not a dead
    knob)."""
    tp_default = _plan(_AM, 13)
    tp_off = _plan(_AM, 13, "none")
    tp_leap = _plan(_AM, 13, "pedal_leap")
    assert tp_default.leap_head is None and tp_off.leap_head is None
    assert tp_leap.leap_head is not None
    notes_default = render_tower_notes(tp_default)
    notes_off = render_tower_notes(tp_off)
    notes_leap = render_tower_notes(tp_leap)
    assert notes_off == notes_default, (
        "bass_idiom='none' must be byte-identical to the default tower render"
    )
    assert notes_leap != notes_default, (
        "bass_idiom='pedal_leap' must change the render -- the low carrier leaps"
    )
    # The low carrier (voice 1) is where the leap lives: it must genuinely differ,
    # and its span must WIDEN (the wide-leap arpeggio reaches higher than the
    # stepwise carrier).
    low_default = [e.midi for e in notes_default if e.voice == 1]
    low_leap = [e.midi for e in notes_leap if e.voice == 1]
    assert low_leap != low_default, "the low voice must carry the leap"
    assert max(low_leap) - min(low_leap) > max(low_default) - min(low_default), (
        "the pedal_leap low carrier must span WIDER than the stepwise carrier"
    )
