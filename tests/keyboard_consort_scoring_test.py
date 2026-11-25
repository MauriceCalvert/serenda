"""The keyboard-consort scoring path (publish path; docs/Tier3_Design/nvoice_parts.md S2.3).

A KEYBOARD consort seats every part on one keyboard: its rows name the hand each part sits on (the foundation on
the left, every other part on the right), and its formation puts every part on one body with `band: body`, so the
hands plan in the keyboard's union band -- the same scoring the keyboard genres get with no consort at all (the
default binding). This is what lets a keyboard genre publish through that keyboard's fx_source. ANY two-hand
keyboard works -- harpsichord, clavichord, organ, piano. A single-line consort (recorder/viol) seats each part on
its own player.

Falsifiable: a keyboard row seated on the wrong hand names the wrong Instrument, and a single-line consort
scored as one body would share one compass.
"""
from common.formation_binding import load_default_binding
from driver_scoring import scoring_from_formation
from mix.consort import load_consort


def check_harpsichord_consort_scores_as_the_default_keyboard():
    binding, _mix = load_consort("harpsichord", voice_count=2)
    scoring = scoring_from_formation(binding)
    # Both parts ride ONE keyboard body (the two hands), top = right hand, bottom = left hand -- the same
    # Instruments as the no-consort default binding.
    assert len({inst.body for inst in scoring.assignments.values()}) == 1
    assert scoring.assignments[0].name == "harpsichord_rh"
    assert scoring.assignments[1].name == "harpsichord_lh"
    assert scoring.assignments == scoring_from_formation(load_default_binding(voice_count=2)).assignments


def check_any_two_hand_keyboard_scores_as_its_own_keyboard():
    # The generalisation (2026-07-12): a two-hand keyboard other than the harpsichord -- organ, piano,
    # clavichord -- scores through its OWN hands.
    binding, _mix = load_consort("organ", voice_count=2)
    scoring = scoring_from_formation(binding)
    assert len({inst.body for inst in scoring.assignments.values()}) == 1
    assert {inst.stem for inst in scoring.assignments.values()} == {"organ"}
    assert scoring.assignments[0].name == "organ_rh"
    assert scoring.assignments[1].name == "organ_lh"


def check_monophonic_consort_seats_each_part_on_its_own_player():
    binding, _mix = load_consort("recorders_viol", voice_count=4)
    scoring = scoring_from_formation(binding)
    # Three recorders over a bass viol: each part is its own single-line instrument on its own body.
    assert [scoring.assignments[i].name for i in range(4)] == [
        "recorder_soprano", "recorder_alto", "recorder_bass", "viol_bass"]
    assert len({scoring.assignments[i].body for i in range(4)}) == 4
