"""The dominant-pedal build + ta-da-DAAH cadence (prelude_refactor_plan.md
fix A dominant-pedal slice + fix D cadence; operator 2026-07-04: "the buildup to
the PAC is great ... we need a ta-da-DAAH", grounded in BWV 846/939).

Falsifiable: the pedal must LENGTHEN preserving its V7/I6-4 alternation, its
figure must RISE across the build (a STATIC long pedal loops -- the repetition
gate flags it), the cadence must BREAK the figure into a FULL, long tonic (not
the bare two-note close), the pedal bass must resolve 5->1 at the arrival, and
``grand`` (no pedal) must be byte-untouched.
"""

from fractions import Fraction

from figuration.fortspinnung.engine_library import load_register
from figuration.fortspinnung.forms_load import load_form
from figuration.fortspinnung.full_prelude import _lengthen_pedal, compose_full_prelude
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.period import cadential_close
from figuration.fortspinnung.plan_data import load_ending_lock
from figuration.fortspinnung.prelude import pedal_ramp_anchor, step_spans

_REG = load_register("low")
_C = Key(0, "major")


def check_pedal_lengthens_preserving_the_alternation() -> None:
    """``pedal: 8`` stretches the doorstep lock to 17 steps -- eight V7<->I6/4
    swings then a closing V7 -- without changing its harmony (the 846 device)."""
    long = _lengthen_pedal(load_ending_lock(), 8)
    assert len(long) == 17, len(long)
    assert all(s == long[0] for s in long[0::2]), "every even step must be the V7"
    assert all(s == long[1] for s in long[1::2]), "every odd step must be the I6/4"
    assert long[0].degree == 5 and long[0].seventh and long[1].degree == 1


def check_pedal_ramp_rises_over_the_build_and_is_off_elsewhere() -> None:
    """The figure climbs across the pedal (the 846 rising upper voices, and what
    de-loops a static pedal); off the pedal, and with no ramp, the arch stands."""
    steps, ramp = 50, (17, 9)
    assert pedal_ramp_anchor(_REG, 10, steps, ramp) is None
    first = pedal_ramp_anchor(_REG, steps - 17, steps, ramp)
    last = pedal_ramp_anchor(_REG, steps - 1, steps, ramp)
    assert first == _REG.soprano_anchor
    assert last == _REG.soprano_anchor + 9 and first < last
    assert pedal_ramp_anchor(_REG, 10, steps, None) is None


def check_cadence_is_ta_da_daah_over_the_resolving_bass() -> None:
    """Three attacks -- two short (ta, da) over the held dominant, one long full
    tonic (DAAH) where the bass drops 5->1; the soprano falls 3-2-1."""
    ev = cadential_close(reg=_REG, key_pc=0, mode="major", t=Fraction(0))
    by_onset: dict = {}
    for e in ev:
        by_onset.setdefault(e.onset, []).append(e)
    onsets = sorted(by_onset)
    assert len(onsets) == 3, onsets
    ta, da, daah = (by_onset[o] for o in onsets)
    assert all(e.duration == Fraction(1, 8) for e in ta + da), "ta/da are short"
    assert all(e.duration >= 1 for e in daah), "the DAAH is held long"
    assert len(daah) >= 3, "the DAAH is a FULL tonic, not two notes"
    assert min(e.midi for e in ta) % 12 == 7 and min(e.midi for e in da) % 12 == 7  # dominant bass
    assert min(e.midi for e in daah) % 12 == 0                                      # tonic bass (resolved)
    top = lambda chord: max(e.midi for e in chord if e.voice == 0)
    assert top(ta) % 12 == 4 and top(da) % 12 == 2 and top(daah) % 12 == 0          # soprano 3-2-1


def check_evolved_builds_and_cadences_while_grand_is_untouched() -> None:
    """End to end: the mixed form's pedal figure RISES and its close is a full
    held tonic cadence; grand keeps the bare two-note close_pac (byte-untouched)."""
    ev, plan, head, end = compose_full_prelude(home=_C, notes=5, repeats=2, form=load_form("evolved"))
    lock_len = 2 * load_form("evolved").pedal + 1
    onsets: list[Fraction] = []
    acc = Fraction(0)
    for s in step_spans(plan, head):
        onsets.append(acc)
        acc += s
    pedal_start = onsets[len(plan) - lock_len]
    quarter = onsets[len(plan) - lock_len + 4]
    hi = [e.midi for e in ev if e.voice == 0 and e.onset >= pedal_start]
    early = [e.midi for e in ev if e.voice == 0 and pedal_start <= e.onset < quarter]
    assert max(hi) > max(early), "the pedal figure must RISE (else it loops -- the repetition gate)"
    final = [e for e in ev if e.onset == max(x.onset for x in ev)]
    assert len(final) >= 3, "the mixed close must be a full tonic chord, not two notes"
    assert {e.midi % 12 for e in final} <= {0, 4, 7} and 0 in {e.midi % 12 for e in final}
    assert all(e.duration >= 1 for e in final), "the DAAH is held long"
    g, _, _, _ = compose_full_prelude(home=_C, notes=5, repeats=2)   # grand: no pedal
    gfinal = [e for e in g if e.onset == max(x.onset for x in g)]
    assert len(gfinal) == 2 and all(e.duration == Fraction(1, 2) for e in gfinal), gfinal
