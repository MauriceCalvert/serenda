"""The voicing spine (grammar Step 0). Technical: spreads are ascending
chord-tone stacks with p0 on the pinned/root bass pitch and p1 strictly under
the running figure's floor, voice-led (p1 moves by common tone or step-ish
motion on the wheel) and deterministic; a register whose bass meets the floor
throws (reject fixture). Musical: the voiced full prelude turns held floors
into the 846 sustained dyad whose inner line walks; the pedal never leaps
over its own inner tone (the lifted chord drops it); no voice crossing on the
16th grid and no pitch sounds contiguously for a bar (the drone rule survives
the dyad). Falsifiable: voiced=False renders different bytes (inert knob)."""

from dataclasses import replace
from fractions import Fraction

import pytest

from figuration.fortspinnung.audition import events_to_midi_bytes
from figuration.fortspinnung.engine_library import load_register
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.keys import Key
from figuration.fortspinnung.prelude import step_spans
from figuration.fortspinnung.textures import LegTexture
from figuration.fortspinnung.voicing import voice_spreads

_REG = load_register("low")
_FLOOR = _REG.soprano_anchor - _REG.ladder_half
# the C-major wheel's chords as (pcs, bass_pc): C F B(o) Em Am Dm G C
_WHEEL = tuple((frozenset(pcs), pcs[0]) for pcs in
               ((0, 4, 7), (5, 9, 0), (11, 2, 5), (4, 7, 11),
                (9, 0, 4), (2, 5, 9), (7, 11, 2), (0, 4, 7)))


_SPANS = (Fraction(7, 16),) * len(_WHEEL)


def check_spreads_are_voiced_chords() -> None:
    """Ascending 5-tone chord-member stacks; p0 = bass pc in the held
    register; p1 below the figure floor; two runs identical (A005)."""
    spreads = voice_spreads(chords=_WHEEL, reg=_REG, spans=_SPANS)
    assert spreads == voice_spreads(chords=_WHEEL, reg=_REG, spans=_SPANS)
    for (pcs, bass_pc), s in zip(_WHEEL, spreads):
        assert list(s) == sorted(set(s)), f"spread not strictly ascending: {s}"
        assert all(p % 12 in pcs for p in s), f"non-chord tone in {s} for {sorted(pcs)}"
        assert s.p0 == bass_pc + _REG.bass_base and s.p1 < _FLOOR


def check_p1_walks_the_wheel_but_never_drones_a_bar() -> None:
    """The structural inner line moves by common tone or near-step (<= 3
    semitones) around the descending-fifths wheel, holding at least one
    common tone -- a per-chord re-seat would leap and never hold. At long
    (augmented) spans, a common tone that would sound a full bar must step
    instead (the harpsichord drone rule reaches the dyad)."""
    p1s = [s.p1 for s in voice_spreads(chords=_WHEEL, reg=_REG, spans=_SPANS)]
    deltas = [b - a for a, b in zip(p1s, p1s[1:])]
    assert all(abs(d) <= 3 for d in deltas), f"p1 leaps: {p1s}"
    assert any(d == 0 for d in deltas), f"p1 never holds a common tone: {p1s}"
    twice = (_WHEEL[0], _WHEEL[0])
    long_spans = (Fraction(1, 2), Fraction(1, 2))
    held = voice_spreads(chords=twice, reg=_REG, spans=long_spans)
    assert held[0].p1 != held[1].p1, "a bar-long inner common tone must move"


def check_impossible_register_throws() -> None:
    """Reject fixture: a register whose figure floor sits on the bass leaves
    p1 no room -- voice_spreads must throw naming the register fix."""
    cramped = replace(_REG, soprano_anchor=_REG.bass_base + 1, ladder_half=0)
    with pytest.raises(AssertionError, match="figure floor"):
        voice_spreads(chords=_WHEEL[:1], reg=cramped, spans=_SPANS[:1])


_HELD_MAP = (LegTexture(intensity="held", chords_per_lead=4),
             LegTexture(intensity="held"),
             LegTexture(intensity="sparse", chords_per_lead=3),
             LegTexture(intensity="broken"),
             LegTexture(intensity="held", solo_tail=1))


def check_voiced_held_floor_is_the_846_dyad() -> None:
    """A voiced HELD floor sounds TWO sustained low-voice pitches per chord
    (bass + inner line, the inner one walking); unvoiced sounds one; the
    knob changes the bytes (not inert). Pinned on the held map -- the
    shipped map's floors are the #0121 engines, which carry the same inner
    tone over their own figures (prelude_accompany_test)."""
    events, plan, head, _ = compose_full_prelude(home=Key(0, "major"), notes=5, repeats=2,
                                                 textures=_HELD_MAP)
    spans = step_spans(plan, head)
    on: list[Fraction] = [Fraction(0)]
    for s in spans:
        on.append(on[-1] + s)
    still = [i for i, ps in enumerate(plan) if ps.lead_high is None
             and ps.intensity == "held" and not ps.solo][:5]
    inner: list[int] = []
    for i in still:
        lows = sorted(e.midi for e in events if e.voice == 1
                      and on[i] <= e.onset < on[i + 1])
        assert len(lows) == 2 and lows[0] < lows[1], f"chord {i}: dyad expected, got {lows}"
        inner.append(lows[1])
    assert any(b != a for a, b in zip(inner, inner[1:])), f"inner line static: {inner}"
    bare, _, _, _ = compose_full_prelude(home=Key(0, "major"), notes=5, repeats=2,
                                         textures=_HELD_MAP, voiced=False)
    assert events_to_midi_bytes(events) != events_to_midi_bytes(bare), "voiced knob is inert"


def check_voiced_render_keeps_register_and_drone_laws() -> None:
    """Negative-musical on the voiced render: the inner tone never sounds at
    or above the lifted pedal (no leap-over), no voice crossing on the 16th
    grid, and no SUSTAINED pitch drones contiguously for >= 1 bar (the
    harpsichord rule; articulated 8th/16th accompaniment notes -- the walk,
    the pulse, mordents -- are plucks, not drones, and a passing one at the
    same pitch does not extend a sustain's run)."""
    for home in (Key(0, "major"), Key(7, "major")):
        events, plan, head, end = compose_full_prelude(home=home, notes=5, repeats=2)
        lows = sorted(((e.onset, e.onset + e.duration, e.midi) for e in events
                       if e.voice == 1))
        his = sorted(((e.onset, e.onset + e.duration, e.midi) for e in events
                      if e.voice == 0))
        k = 0
        while k * Fraction(1, 16) < end:
            t = k * Fraction(1, 16)
            hi = min((m for on, off, m in his if on <= t < off), default=None)
            lo = max((m for on, off, m in lows if on <= t < off), default=None)
            assert hi is None or lo is None or hi >= lo, f"crossing at {t}: {hi} < {lo}"
            k += 1
        runs: dict[int, tuple[Fraction, Fraction]] = {}
        sustained = [(on, off, m) for on, off, m in sorted(lows + his)
                     if off - on > Fraction(3, 16)]
        for on, off, m in sustained:
            start, prev_off = runs.get(m, (on, on))
            start = start if on == prev_off else on
            runs[m] = (start, off)
            assert off - start < Fraction(1), f"pitch {m} sounds {off - start} >= a bar"