"""The notional per-voice compass the canon solver seats and gates in (canon.canon_compass, design
section 6, Stage 3): a keyboard keeps the shipped two-hand split; a distinct-body consort seats each
voice in its own instrument's real sounding compass. Pure -- no solve, no compose."""

from types import SimpleNamespace

from canon.canon_compass import KEYBOARD_NOTIONAL, notional_compass


def check_keyboard_is_the_shipped_two_hand_split():
    # instrumentation is None == a keyboard (one shared body): the octave canon's register, unchanged.
    kb = notional_compass(brief=SimpleNamespace(instrumentation=None))
    assert kb is KEYBOARD_NOTIONAL
    assert kb == {0: (48, 84), 1: (36, 72)}


def check_consort_seats_each_voice_in_its_own_instrument():
    # a distinct-body duo: voice 0 the alto recorder, voice 1 the bass recorder -- offset registers,
    # so the two canon voices keep their own bands (the treble/bass separation a keyboard fuses).
    c = notional_compass(brief=SimpleNamespace(instrumentation=("recorder_alto", "recorder_bass")))
    assert set(c) == {0, 1}
    assert c[0][0] > c[1][0] and c[0][1] > c[1][1], (
        f"the alto {c[0]} must sit above the bass recorder {c[1]}")


def check_consort_compass_matches_the_render_gate():
    # the draw's notional band IS the render gate's per-voice compass (Scoring.voice_compass), so a
    # solution clean at the draw is clean at the render -- the two must be the same numbers.
    from driver_scoring import scoring_from_instrumentation
    instr = ("violin", "cello")
    c = notional_compass(brief=SimpleNamespace(instrumentation=instr))
    gate = scoring_from_instrumentation(instr).voice_compass()
    assert c == gate
