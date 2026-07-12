"""The keyboard-ensemble scoring path (publish path).

A KEYBOARD ensemble names ONE multi-actuator instrument (a keyboard's two hands)
for every voice; those actuators are hands, not monophonic forces, so
`scoring_from_ensemble` must score them through the keyboard pair
(`keyboard_scoring`) -- the same scoring the keyboard genres get with no ensemble
at all. This is what lets a keyboard genre publish through that keyboard's
fx_source. ANY two-hand keyboard works -- harpsichord, clavichord, organ, piano --
not just the harpsichord (generalised 2026-07-12). A monophonic CONSORT
(recorder/viol) keeps the forces path.

Falsifiable: without the keyboard branch, a keyboard binding routes through
`scoring_from_forces` -> `_monophonic_instrument`, which REJECTS a 2-actuator
instrument (a forces voice rides one actuator); and the consort case falsifies the
branch firing too eagerly.
"""
from driver_scoring import scoring_from_ensemble
from mix.ensemble import load_ensemble


def check_harpsichord_ensemble_scores_as_the_keyboard_pair():
    binding, _mix = load_ensemble("harpsichord", voice_count=2)
    scoring = scoring_from_ensemble(binding)
    # Both voices ride ONE harpsichord body (the two hands), top = right hand,
    # bottom = left hand -- byte-identical to the no-ensemble keyboard default.
    assert {inst.body for inst in scoring.assignments.values()} == {"harpsichord"}
    assert scoring.assignments[0].name == "harpsichord_rh"
    assert scoring.assignments[1].name == "harpsichord_lh"


def check_any_two_hand_keyboard_scores_as_its_own_keyboard_pair():
    # The generalisation (2026-07-12): a two-hand keyboard other than the
    # harpsichord -- organ, piano, clavichord -- scores through its OWN keyboard
    # pair. Falsifiable: the old code asserted "the only multi-actuator keyboard is
    # 'harpsichord'" and rejected these before the scorer was generalised.
    binding, _mix = load_ensemble("organ", voice_count=2)
    scoring = scoring_from_ensemble(binding)
    assert {inst.body for inst in scoring.assignments.values()} == {"organ"}
    assert scoring.assignments[0].name == "organ_rh"
    assert scoring.assignments[1].name == "organ_lh"


def check_monophonic_consort_keeps_the_forces_path():
    binding, _mix = load_ensemble("florence", voice_count=2)
    scoring = scoring_from_ensemble(binding)
    # A recorder-over-viol consort: each voice is its own single-line instrument
    # on its own body, NOT the keyboard pair (the branch must not fire here).
    assert scoring.assignments[0].name == "recorder_alto"
    assert scoring.assignments[1].name == "viol_bass"
    assert scoring.assignments[0].body != scoring.assignments[1].body
