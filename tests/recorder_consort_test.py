"""Checks for the Baroque recorder consort render scaffold (VCSL recorders in
Sforzando) -- the free, dry, period-correct render that replaced the
reverb-drowned BFO path.

Falsifiable: a typo'd articulation label, an out-of-range pan/level, a renamed
recorder compass, or a wrong target dynamic mode makes load_ensemble / load_target
throw and these checks fail.
"""
from fractions import Fraction

from mix.ensemble import EnsembleBinding, EnsembleMix, load_ensemble
from humanisation.target import RenderTarget, load_target


def check_recorder_consort_loads_and_splits() -> None:
    # the operator-preferred consort: alto/tenor/bass, all edge-blown (no vibrato,
    # no reed nasality). Stepped registers alto > tenor > bass.
    binding, mix = load_ensemble("baroque_recorder_consort", voice_count=3)
    assert isinstance(binding, EnsembleBinding) and isinstance(mix, EnsembleMix)
    assert binding.instruments == ("recorder_alto", "recorder_tenor", "recorder_bass")
    assert tuple(m.name for m in mix.mixes) == (
        "vcsl_recorder_alto", "vcsl_recorder_tenor", "vcsl_recorder_bass")
    assert mix.pans == (-0.2, 0.2, 0.0)
    # balance is the M3 re-apportioned duck (-5 dB level ride + 6-velocity bite)
    assert mix.balance.duck.level_db == -5.0
    assert mix.balance.duck.velocity_trim == 6
    assert mix.balance.duck.fill_for("staccato", mix.mixes[1]) == Fraction(55, 100)


def check_recorder_consort_high_loads_and_splits() -> None:
    # the brighter sibling: soprano/alto/tenor, sitting a register up.
    binding, mix = load_ensemble("baroque_recorder_consort_high", voice_count=3)
    assert binding.instruments == (
        "recorder_soprano", "recorder_alto", "recorder_tenor")
    assert tuple(m.name for m in mix.mixes) == (
        "vcsl_recorder_soprano", "vcsl_recorder_alto", "vcsl_recorder_tenor")
    assert mix.pans == (-0.2, 0.2, 0.0)


def check_ships_vcsl_recorder_target() -> None:
    # VCSL "- Sustain" recorders are bare velocity-mapped SFZ (no CC/LFO/keyswitch),
    # so the target is velocity mode -- no dynamic CC, articulation by duration.
    t: RenderTarget = load_target("vcsl_recorder")
    assert t.dynamic_mode == "velocity"
    assert t.dynamic_cc is None and t.expression_cc is None
    assert t.artic_mode == "duration"
    assert t.keyswitch == {}
