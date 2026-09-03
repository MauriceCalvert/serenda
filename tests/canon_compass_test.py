"""The notional per-voice compass the canon solver seats and gates in (canon.canon_compass, design
section 6, Stage 3): a keyboard derives its two-hand split from the instrument's own tessitura; a
distinct-body consort seats each voice in its own instrument's real sounding compass. Pure -- no
solve, no compose."""

from types import SimpleNamespace

from canon.canon_compass import notional_compass


def check_keyboard_band_is_derived_from_the_instrument():
    # instrumentation None == a keyboard: voice 0 in the harpsichord's upper tessitura (84), voice 1 an
    # octave below -- DERIVED from the instrument, so a tighter keyboard's band drops with its tessitura
    # instead of a fixed absolute band overflowing the narrower compass (the footgun this replaces).
    kb = notional_compass(brief=SimpleNamespace(instrumentation=None, consort=None))
    assert set(kb) == {0, 1}
    assert kb[0][1] == 84, f"voice 0 tops at the harpsichord right-hand tessitura_high, got {kb[0]}"
    assert kb[1] == (kb[0][0] - 12, kb[0][1] - 12), f"voice 1 is an octave below voice 0, got {kb}"
    assert kb[0][0] > kb[1][0], "voice 0 sits above voice 1"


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
