"""Checks for the ensemble loader + the A005-boundary loader split (render_mix
spec section 2 / test matrix rows 2-3). Every rejection ships a fixture it must
throw on; row 3 pins that the planner-facing EnsembleBinding carries no render
field, so a render value can never reach the engraving and perturb the .note."""
import dataclasses
from fractions import Fraction

import pytest

from mix.ensemble import (
    EnsembleBinding,
    EnsembleMix,
    EnsembleVoice,
    build_ensemble,
    load_ensemble,
    validate_ensemble_libraries,
)
from mix.instrument_mix import InstrumentMix


def _voice(index: int, **over) -> dict:
    base: dict = {"index": index, "instrument": "recorder_alto",
                  "profile": "harpsichord", "mix": "flute_concert"}
    base.update(over)
    return base


_GOOD: dict = {
    "voices": [_voice(0), _voice(1, instrument="recorder_tenor"),
               _voice(2, instrument="recorder_bass")],
    "balance": {
        "ramp_ms": 120.0,
        "lead": {"level_db": 0.0},
        "duck": {"level_db": -5.0, "velocity_trim": 14, "default_fill": 1.02,
                 "articulation": {"staccato": {"fill": 0.55}}},
    },
}


def _build(overrides: dict):
    data: dict = {**_GOOD, **overrides}
    return build_ensemble(data=data, name="probe")


# --- structural rejections (row 2) -----------------------------------------


def check_good_descriptor_builds() -> None:
    ens = build_ensemble(data=_GOOD, name="probe")
    assert len(ens.voices) == 3
    assert ens.balance.duck.velocity_trim == 14


def check_rejects_duplicate_index() -> None:
    with pytest.raises(AssertionError):
        _build({"voices": [_voice(0), _voice(0), _voice(2)]})


def check_rejects_index_gap() -> None:
    with pytest.raises(AssertionError):
        _build({"voices": [_voice(0), _voice(1), _voice(3)]})


def check_rejects_pan_out_of_range() -> None:
    with pytest.raises(AssertionError):
        _build({"voices": [_voice(0, pan=1.5), _voice(1), _voice(2)]})


def check_rejects_send_out_of_range() -> None:
    with pytest.raises(AssertionError):
        _build({"voices": [_voice(0, send=-0.1), _voice(1), _voice(2)]})


def check_rejects_level_db_out_of_range() -> None:
    # the static per-voice seat level is bounded to the mix dB envelope
    # [DUCK_DB_MIN, LEAD_DB_MAX] = [-24, 6]; a faulty descriptor throws.
    with pytest.raises(AssertionError):
        _build({"voices": [_voice(0, level_db=-99.0), _voice(1), _voice(2)]})


def check_rejects_bool_level_db() -> None:
    # bool is not a number: the dataclass guard fires on direct construction (the
    # YAML parse floats every field, as pan/send do, so a `level_db: true` there
    # coerces to 1.0 -- the guard protects the programmatic construction path).
    with pytest.raises(AssertionError):
        EnsembleVoice(index=0, instrument="x", profile="y", mix="z", level_db=True)


def check_level_db_defaults_to_unity() -> None:
    ens = build_ensemble(data=_GOOD, name="probe")
    assert all(v.level_db == 0.0 for v in ens.voices), (
        "an unset level_db seats the voice at unity (0 dB)"
    )


def check_rejects_positive_duck_level() -> None:
    with pytest.raises(AssertionError):
        _build({"balance": {"lead": {"level_db": 0.0},
                            "duck": {"level_db": 4.0}}})


def check_rejects_lead_level_above_max() -> None:
    with pytest.raises(AssertionError):
        _build({"balance": {"lead": {"level_db": 99.0}, "duck": {"level_db": -5.0}}})


def check_rejects_missing_library_file() -> None:
    ens = _build({"voices": [_voice(0, mix="no_such_mix"), _voice(1), _voice(2)]})
    with pytest.raises(AssertionError):
        validate_ensemble_libraries(ens)


# --- the loader split (row 3) ----------------------------------------------


def check_binding_exposes_no_render_attribute() -> None:
    names: set[str] = {f.name for f in dataclasses.fields(EnsembleBinding)}
    assert names == {"instruments"}, (
        "EnsembleBinding must carry instrument stems ONLY; a render field here "
        "would break the A005 boundary"
    )
    for forbidden in ("pan", "pans", "send", "sends", "level_db", "levels",
                      "balance", "mix", "mixes", "profile", "profiles"):
        assert not hasattr(EnsembleBinding(instruments=("x",)), forbidden)


def check_load_splits_into_two_surfaces() -> None:
    binding, mix = load_ensemble("baroque_recorder_duo", voice_count=2)
    assert isinstance(binding, EnsembleBinding) and isinstance(mix, EnsembleMix)
    assert binding.instruments == ("recorder_alto", "recorder_bass")
    assert all(isinstance(m, InstrumentMix) for m in mix.mixes)
    assert mix.pans == (-0.2, 0.2)
    # no level_db in the descriptor -> both voices seated at unity (0 dB)
    assert mix.levels == (0.0, 0.0)
    # the render surface carries the duck treatment (M3 re-apportioned: -5 dB level
    # ride + a 6-velocity bite; the overlap-glide fills are the approved BFO accomp)
    assert mix.balance.duck.level_db == -5.0
    assert mix.balance.duck.velocity_trim == 6
    assert mix.balance.duck.fill_for("staccato", mix.mixes[1]) == Fraction(55, 100)
    assert mix.balance.duck.fill_for("legato", mix.mixes[1]) == Fraction(102, 100)


def check_harpsichord_seats_the_bass_below_the_treble() -> None:
    # the real harpsichord consort: the left hand (voice 1) is seated -3.0 dB under
    # the right (operator seat 2026-07-12, unified across the harpsichord ensembles).
    # Falsifiable: drop the level_db from data/ensembles/harpsichord.yaml and
    # levels[1] returns to 0.0 == levels[0].
    _binding, mix = load_ensemble("harpsichord", voice_count=2)
    assert mix.levels == (0.0, -3.0)
    assert mix.levels[1] < mix.levels[0], "the bass hand sits under the treble"


def check_rejects_voice_count_mismatch() -> None:
    with pytest.raises(AssertionError):
        load_ensemble("baroque_recorder_duo", voice_count=3)


def check_scoring_function_rejects_an_ensemble_mix() -> None:
    # row 3: the Scoring-building function takes the planner-facing binding ONLY;
    # handing it the render-facing EnsembleMix is the A005-boundary breach the
    # isinstance gate prevents. Falsifiable: drop the gate and this stops raising.
    from driver import scoring_from_ensemble
    _binding, mix = load_ensemble("baroque_recorder_duo", voice_count=2)
    with pytest.raises(AssertionError):
        scoring_from_ensemble(mix)
