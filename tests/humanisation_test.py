"""Checks for the deterministic humanisation layer (src/humanisation).

Each validator ships with a fixture it must reject: the profile guard
rejects an inverted velocity window; humanise rejects a missing base
velocity and a non-positive tempo. The behavioural checks pin the
audible properties -- strong beats louder, paired eighths swung
long-short, output reproducible, velocities inside the instrument
window, onsets non-negative and on the tick grid.
"""
import dataclasses
from fractions import Fraction
from pathlib import Path

import pytest

from common.constants import MIN_PLAYED_VELOCITY
from common.constants_texture import OWNER_SELECTOR_FIRST_IN_ORDER
from common.domain import Note
from humanisation import humanise, load_profile
from humanisation.analysis import (
    FlagContribution,
    HarmonicContext,
    MelodicContext,
    MetricContext,
    NoteContext,
    PhraseContext,
    PhraseSpan,
    VoiceContext,
    phrases_by_bar,
    sum_flag_contributions,
)
from humanisation.profile import (
    HumanisationProfile,
    _DEFAULT_ARTICULATION,
    _DEFAULT_DYNAMICS,
    _DEFAULT_TIMING,
)

_METRE: tuple[int, int] = (4, 4)
_BAR: Fraction = Fraction(1)
_TEMPO: int = 96
_TICKS_PER_WHOLE: int = 1920


def _note(pitch: int, onset: Fraction, duration: Fraction, voice: int) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice,
                degree=1)


def _one_phrase(total: float) -> list[PhraseSpan]:
    return [PhraseSpan(start=0.0, end=total, is_cadential=True)]


def _dynamics_only_profile(**dynamics_overrides: object) -> HumanisationProfile:
    """A profile that exercises one dynamics model at a time: timing and
    articulation off, envelope flat, every additive term zero unless
    overridden."""
    fields: dict[str, object] = dict(
        velocity_min=MIN_PLAYED_VELOCITY,
        velocity_max=127,
        phrase_envelope_strength=0.0,
        metric_weight_range=0,
        harmonic_tension_boost=0,
        contour_range=0,
        voice_balance_melody=0,
        voice_balance_thematic=0,
    )
    fields.update(dynamics_overrides)
    dynamics = dataclasses.replace(_DEFAULT_DYNAMICS, **fields)
    return HumanisationProfile(
        name="dynamics_probe",
        timing=_DEFAULT_TIMING,
        dynamics=dynamics,
        articulation=_DEFAULT_ARTICULATION,
        enabled_models=("dynamics",),
        melody=OWNER_SELECTOR_FIRST_IN_ORDER,
    )


# --- Profile loading / merge -------------------------------------------------


def check_style_overrides_instrument_in_merge() -> None:
    # Test the merge CONTRACT, not the tuned values (which the operator
    # iterates on): an instrument-only field is kept, a field set by both is
    # the style's, a style-only field is supplied. Read the raw YAML so a
    # coefficient tweak never breaks this.
    import yaml

    from common.constants import _ROOT

    hp_dir: Path = _ROOT / "data" / "humanisation"
    hp: dict = yaml.safe_load((hp_dir / "instruments" / "harpsichord.yaml").read_text())
    bq: dict = yaml.safe_load((hp_dir / "styles" / "baroque.yaml").read_text())
    profile = load_profile(instrument="harpsichord", style="baroque")
    # velocity window is set by the instrument only -> kept from the instrument
    assert "velocity_min" not in bq.get("dynamics", {})
    assert profile.dynamics.velocity_min == hp["dynamics"]["velocity_min"]
    # default_gate is set by BOTH -> the style (baroque) wins
    assert profile.articulation.default_gate == bq["articulation"]["default_gate"]
    assert profile.articulation.default_gate != hp["articulation"]["default_gate"]
    # notes_inegales_ratio is set by the style only -> supplied by it
    assert (
        profile.articulation.notes_inegales_ratio
        == bq["articulation"]["notes_inegales_ratio"]
    )


def check_profile_rejects_velocity_min_at_the_arm_velocity() -> None:
    """MUST-REJECT: a velocity floor of 1 lets the dynamics write a played note at the keyswitch
    arm's reserved velocity. HOLD: MIN_PLAYED_VELOCITY is a legal floor."""
    def _profile(velocity_min: int) -> HumanisationProfile:
        return HumanisationProfile(
            name="floor", timing=_DEFAULT_TIMING,
            dynamics=dataclasses.replace(_DEFAULT_DYNAMICS, velocity_min=velocity_min),
            articulation=_DEFAULT_ARTICULATION, enabled_models=("dynamics",),
            melody=OWNER_SELECTOR_FIRST_IN_ORDER)
    with pytest.raises(AssertionError, match="keyswitch arm"):
        _profile(1)
    assert _profile(MIN_PLAYED_VELOCITY).dynamics.velocity_min == MIN_PLAYED_VELOCITY


def _gated(**articulation: float) -> HumanisationProfile:
    return HumanisationProfile(
        name="gates", timing=_DEFAULT_TIMING, dynamics=_DEFAULT_DYNAMICS,
        articulation=dataclasses.replace(_DEFAULT_ARTICULATION, **articulation),
        enabled_models=("articulation",), melody=OWNER_SELECTOR_FIRST_IN_ORDER)


def check_profile_rejects_phrase_end_gate_outside_zero_one() -> None:
    """MUST-REJECT: a phrase end breathes (a shorter note), so a gate above 1 is a slip, and at 0 the gate
    and the consort render's shaping (a ratio of gates) vanish. HOLD: 1 (no breath) is legal."""
    for bad in (1.05, 0.0):
        with pytest.raises(AssertionError, match="phrase_end_gate"):
            _gated(phrase_end_gate=bad)
    assert _gated(phrase_end_gate=1.0).articulation.phrase_end_gate == 1.0


def check_profile_rejects_metric_articulation_outside_zero_one() -> None:
    """MUST-REJECT: a weak beat lifts by metric_articulation, so a negative one lengthens it and 1 zeroes
    the weakest beat's gate. HOLD: 0 (no lift) is legal."""
    for bad in (-0.1, 1.0):
        with pytest.raises(AssertionError, match="metric_articulation"):
            _gated(metric_articulation=bad)
    assert _gated(metric_articulation=0.0).articulation.metric_articulation == 0.0


def check_profile_rejects_a_zero_fast_gate_or_melody_legato() -> None:
    """MUST-REJECT: either one at 0 zeroes a gate, so the render's shaping would divide by zero."""
    for field in ("fast_passage_gate", "melody_legato"):
        with pytest.raises(AssertionError, match=field):
            _gated(**{field: 0.0})


def check_every_shipped_instrument_style_pair_loads() -> None:
    """The bounds hold on every shipped profile, so they refuse only a slip, never the data."""
    root: Path = Path(__file__).resolve().parent.parent / "data" / "humanisation"
    for instrument in sorted(p.stem for p in (root / "instruments").glob("*.yaml")):
        for style in sorted(p.stem for p in (root / "styles").glob("*.yaml")):
            load_profile(instrument=instrument, style=style)


def check_profile_rejects_inverted_velocity_window() -> None:
    bad = dataclasses.replace(
        _DEFAULT_DYNAMICS, velocity_min=90, velocity_max=70)
    with pytest.raises(AssertionError):
        HumanisationProfile(
            name="bad", timing=_DEFAULT_TIMING, dynamics=bad,
            articulation=_DEFAULT_ARTICULATION, enabled_models=("dynamics",),
            melody=OWNER_SELECTOR_FIRST_IN_ORDER)


# --- humanise guards (must reject) ------------------------------------------


def check_humanise_rejects_missing_base_velocity() -> None:
    notes = [_note(60, Fraction(0), Fraction(1, 4), voice=0)]
    with pytest.raises(AssertionError):
        humanise(melody=0, notes=notes, base_velocity={1: 80},
                 profile=load_profile("harpsichord", "baroque"),
                 metre=_METRE, tempo_bpm=_TEMPO, bar_length=_BAR,
                 phrases=_one_phrase(1.0))


def check_humanise_rejects_non_positive_tempo() -> None:
    notes = [_note(60, Fraction(0), Fraction(1, 4), voice=0)]
    with pytest.raises(AssertionError):
        humanise(melody=0, notes=notes, base_velocity={0: 80},
                 profile=load_profile("harpsichord", "baroque"),
                 metre=_METRE, tempo_bpm=0, bar_length=_BAR,
                 phrases=_one_phrase(1.0))


# --- Behaviour ---------------------------------------------------------------


def check_metric_weight_makes_the_downbeat_louder() -> None:
    profile = _dynamics_only_profile(metric_weight_range=20)
    notes = [
        _note(60, Fraction(0), Fraction(1, 4), voice=0),      # downbeat
        _note(60, Fraction(1, 4), Fraction(1, 4), voice=0),   # weak beat 2
    ]
    out = humanise(melody=0, notes=notes, base_velocity={0: 80}, profile=profile,
                   metre=_METRE, tempo_bpm=_TEMPO, bar_length=_BAR,
                   phrases=_one_phrase(0.5), intensity=1.0)
    by_onset = {n.onset: n.velocity for n in out}
    assert by_onset[Fraction(0)] > by_onset[Fraction(1, 4)]


def check_overflowing_dynamics_keep_their_order_not_flat_topped() -> None:
    # An ascending high line whose raw expressive velocities overshoot the
    # window must stay ordered, not collapse onto the ceiling (finding
    # 0039). A hard clamp would make the top two notes both velocity_max.
    profile = _dynamics_only_profile(
        velocity_min=70, velocity_max=90, contour_range=40)
    notes = [
        _note(60, Fraction(0), Fraction(1, 4), voice=0),
        _note(72, Fraction(1, 4), Fraction(1, 4), voice=0),
        _note(84, Fraction(1, 2), Fraction(1, 4), voice=0),
    ]
    out = humanise(melody=0, notes=notes, base_velocity={0: 84}, profile=profile,
                   metre=_METRE, tempo_bpm=_TEMPO, bar_length=_BAR,
                   phrases=_one_phrase(0.75), intensity=1.0)
    by_pitch = {n.pitch: n.velocity for n in out}
    assert by_pitch[60] < by_pitch[72] < by_pitch[84]
    assert by_pitch[84] <= profile.dynamics.velocity_max


def check_notes_inegales_swings_paired_eighths_long_short() -> None:
    profile = load_profile(instrument="harpsichord", style="baroque")
    notes = [
        _note(60, Fraction(0), Fraction(1, 8), voice=0),
        _note(62, Fraction(1, 8), Fraction(1, 8), voice=0),
    ]
    out = humanise(melody=0, notes=notes, base_velocity={0: 80}, profile=profile,
                   metre=_METRE, tempo_bpm=_TEMPO, bar_length=_BAR,
                   phrases=_one_phrase(0.25), intensity=1.0)
    first = next(n for n in out if n.pitch == 60)
    second = next(n for n in out if n.pitch == 62)
    assert first.duration > second.duration
    # And the short note's onset is pushed back to where the long one ends.
    assert second.onset > Fraction(1, 8)


def check_humanise_is_deterministic() -> None:
    profile = load_profile(instrument="harpsichord", style="baroque")
    notes = [
        _note(72, Fraction(0), Fraction(1, 8), voice=0),
        _note(60, Fraction(0), Fraction(1, 4), voice=1),
        _note(74, Fraction(1, 8), Fraction(1, 8), voice=0),
    ]
    kwargs = dict(base_velocity={0: 84, 1: 72}, profile=profile, metre=_METRE,
                  tempo_bpm=_TEMPO, bar_length=_BAR, phrases=_one_phrase(0.25))
    first = humanise(melody=0, notes=notes, **kwargs)
    second = humanise(melody=0, notes=notes, **kwargs)
    assert first == second


def check_velocities_stay_inside_the_profile_window() -> None:
    profile = load_profile(instrument="harpsichord", style="baroque")
    notes = [
        _note(84, Fraction(0), Fraction(1, 8), voice=0),    # very high
        _note(36, Fraction(0), Fraction(1, 2), voice=1),    # very low
        _note(86, Fraction(1, 8), Fraction(1, 8), voice=0),
    ]
    out = humanise(melody=0, notes=notes, base_velocity={0: 84, 1: 72}, profile=profile,
                   metre=_METRE, tempo_bpm=_TEMPO, bar_length=_BAR,
                   phrases=_one_phrase(0.5))
    for n in out:
        assert profile.dynamics.velocity_min <= n.velocity \
            <= profile.dynamics.velocity_max


def check_onsets_are_non_negative_and_on_the_tick_grid() -> None:
    profile = load_profile(instrument="harpsichord", style="baroque")
    notes = [
        _note(72, Fraction(0), Fraction(1, 8), voice=0),
        _note(60, Fraction(0), Fraction(1, 4), voice=1),
        _note(71, Fraction(1, 8), Fraction(1, 8), voice=0),
    ]
    out = humanise(melody=0, notes=notes, base_velocity={0: 84, 1: 72}, profile=profile,
                   metre=_METRE, tempo_bpm=_TEMPO, bar_length=_BAR,
                   phrases=_one_phrase(0.25))
    for n in out:
        assert n.onset >= Fraction(0)
        assert n.duration > Fraction(0)
        assert (n.onset * _TICKS_PER_WHOLE).denominator == 1
        assert (n.duration * _TICKS_PER_WHOLE).denominator == 1


def check_humanised_performance_differs_from_mechanical() -> None:
    profile = load_profile(instrument="harpsichord", style="baroque")
    base = {0: 84, 1: 72}
    notes = [
        _note(72, Fraction(0), Fraction(1, 8), voice=0),
        _note(60, Fraction(0), Fraction(1, 4), voice=1),
        _note(74, Fraction(1, 8), Fraction(1, 8), voice=0),
        _note(76, Fraction(1, 4), Fraction(1, 8), voice=0),
    ]
    out = humanise(melody=0, notes=notes, base_velocity=base, profile=profile,
                   metre=_METRE, tempo_bpm=_TEMPO, bar_length=_BAR,
                   phrases=_one_phrase(0.5))
    # Velocity is no longer the flat per-voice constant.
    assert any(n.velocity != base[n.voice] for n in out)
    # At least one onset has moved off its mechanical position.
    mechanical = {(n.pitch, n.voice): n.onset for n in notes}
    assert any(n.onset != mechanical[(n.pitch, n.voice)] for n in out)


def check_zero_intensity_leaves_the_notes_mechanical() -> None:
    profile = load_profile(instrument="harpsichord", style="baroque")
    # Bases must sit inside the harpsichord window [62, 74] (recalibrated to the
    # Zell condition): "mechanical" = the base as the instrument can sound it, so
    # a base above the ceiling is legitimately clamped and would not be a no-op.
    base = {0: 72, 1: 64}
    notes = [
        _note(72, Fraction(0), Fraction(1, 8), voice=0),
        _note(60, Fraction(0), Fraction(1, 4), voice=1),
        _note(74, Fraction(1, 8), Fraction(1, 8), voice=0),
    ]
    out = humanise(melody=0, notes=notes, base_velocity=base, profile=profile,
                   metre=_METRE, tempo_bpm=_TEMPO, bar_length=_BAR,
                   phrases=_one_phrase(0.25), intensity=0.0)
    mechanical = {(n.pitch, n.voice): n for n in notes}
    for n in out:
        src = mechanical[(n.pitch, n.voice)]
        assert n.onset == src.onset
        assert n.duration == src.duration
        assert n.velocity == base[n.voice]


def check_higher_intensity_shifts_onsets_further() -> None:
    profile = load_profile(instrument="harpsichord", style="baroque")
    base = {0: 84, 1: 72}
    notes = [
        _note(72, Fraction(0), Fraction(1, 4), voice=0),
        _note(60, Fraction(0), Fraction(1, 4), voice=1),
        _note(76, Fraction(1, 4), Fraction(1, 4), voice=0),
    ]
    kwargs = dict(base_velocity=base, profile=profile, metre=_METRE,
                  tempo_bpm=_TEMPO, bar_length=_BAR, phrases=_one_phrase(0.5))
    gentle = humanise(melody=0, notes=notes, intensity=0.2, **kwargs)
    strong = humanise(melody=0, notes=notes, intensity=1.0, **kwargs)
    mechanical = {(n.pitch, n.voice): n.onset for n in notes}

    def total_shift(performed: list) -> Fraction:
        return sum(
            (abs(p.onset - mechanical[(p.pitch, p.voice)]) for p in performed),
            Fraction(0),
        )

    assert total_shift(strong) > total_shift(gentle)


def check_phrases_by_bar_marks_the_final_span_cadential() -> None:
    spans = phrases_by_bar(total_whole=4.0, bar_whole=1.0, bars_per_phrase=2)
    assert len(spans) == 2
    assert spans[-1].is_cadential
    assert not spans[0].is_cadential


# --- Declarative flag contributions (A2) -------------------------------------


def _flag_ctx(is_downbeat: bool, is_melody: bool) -> NoteContext:
    """A neutral NoteContext with two fields the test toggles."""
    return NoteContext(
        phrase=PhraseContext(
            phrase_id=0, position_in_phrase=0.0, distance_to_peak=0.0,
            is_phrase_boundary=False, boundary_type="none"),
        metric=MetricContext(
            metric_weight=0.0, is_downbeat=is_downbeat, is_syncopation=False,
            beat_subdivision=1, bar_position=0.0, grid_mean_weight=0.0),
        harmonic=HarmonicContext(
            tension=0.0, is_resolution=False, is_prepared_dissonance=False,
            interval_class=0),
        melodic=MelodicContext(
            interval_from_previous=0, is_leap=False, is_peak=False,
            is_trough=False, contour_direction=0),
        voice=VoiceContext(
            is_melody=is_melody, is_thematic=False, activity_ratio=1.0,
            voice_id=0),
    )


def check_flag_contributions_add_only_when_predicate_holds() -> None:
    """sum_flag_contributions includes an amount iff its predicate holds.
    The unconditional-sum regression (ignoring `applies`) would wrongly add
    the non-firing 7.0 onto a non-melody note."""
    rules = (
        FlagContribution(
            applies=lambda ctx: ctx.metric.is_downbeat, amount=5.0),
        FlagContribution(
            applies=lambda ctx: ctx.voice.is_melody, amount=7.0),
    )
    downbeat_inner = _flag_ctx(is_downbeat=True, is_melody=False)
    assert sum_flag_contributions(ctx=downbeat_inner, rules=rules) == 5.0
    both = _flag_ctx(is_downbeat=True, is_melody=True)
    assert sum_flag_contributions(ctx=both, rules=rules) == 12.0
    neither = _flag_ctx(is_downbeat=False, is_melody=False)
    assert sum_flag_contributions(ctx=neither, rules=rules) == 0


def check_final_ritardando_slows_only_the_closing_bars() -> None:
    """The piece-final ritardando (#0207) pushes the closing notes later (a
    deceleration) and leaves notes before the window untouched; a deeper decel slows
    the end more. Falsifiable: a broken model that nudges every note, or none, fails."""
    import dataclasses as _dc
    from humanisation.analysis import PerfNote
    from humanisation.profile_model import _DEFAULT_TIMING
    from humanisation.timing_final_rit import _final_ritardando_offsets

    # 12 whole-notes of evenly spaced quarter notes (onset step 0.25 whole).
    notes = [PerfNote(index=i, pitch=60, onset=i * 0.25, duration=0.25,
                      voice=0, velocity=80, is_thematic=False) for i in range(48)]
    prof = _DEFAULT_TIMING  # final_decel 0.5, window 4.0 whole-notes; end = 12.0
    off = _final_ritardando_offsets(notes, tempo_bpm=60, profile=prof)

    end = max(n.onset + n.duration for n in notes)          # 12.0
    win_start = end - prof.rubato_final_window_whole         # 8.0
    # Notes entirely before the window are unmoved.
    assert all(o == 0.0 for n, o in zip(notes, off) if n.onset <= win_start)
    # Inside the window the deceleration accumulates and never runs backwards.
    assert off == sorted(off)
    assert off[-1] > 0.0                                     # the last note is pushed later
    # A deeper decel slows the close more.
    deep = _final_ritardando_offsets(
        notes, tempo_bpm=60, profile=_dc.replace(prof, rubato_final_decel=0.3))
    assert deep[-1] > off[-1]
    # No window -> no ritardando (the guard).
    none = _final_ritardando_offsets(
        notes, tempo_bpm=60, profile=_dc.replace(prof, rubato_final_window_whole=0.0))
    assert all(o == 0.0 for o in none)


def check_contour_reads_each_line_against_its_own_centre() -> None:
    """Two voices an octave and a half apart play the same shape: each gets the same contour, so the higher
    voice is NOT louder for being higher (operator 2026-10-03; an absolute reference made it so)."""
    profile = _dynamics_only_profile(contour_range=20)
    shape = [0, 2, 4]
    notes = ([_note(48 + d, Fraction(i, 4), Fraction(1, 4), voice=1) for i, d in enumerate(shape)]
             + [_note(67 + d, Fraction(i, 4), Fraction(1, 4), voice=0) for i, d in enumerate(shape)])
    out = humanise(melody=0, notes=notes, base_velocity={0: 64, 1: 64}, profile=profile,
                   metre=_METRE, tempo_bpm=_TEMPO, bar_length=_BAR,
                   phrases=_one_phrase(0.75), intensity=1.0)
    by_voice = {v: [n.velocity for n in sorted(out, key=lambda n: n.onset) if n.voice == v] for v in (0, 1)}
    assert by_voice[0] == by_voice[1] and by_voice[0][0] < by_voice[0][2]


def _melody_probe(thematic_spans: list[tuple[float, float]]) -> dict[int, int]:
    profile = _dynamics_only_profile(voice_balance_melody=12)
    notes = [_note(72, Fraction(0), Fraction(1, 4), voice=0), _note(60, Fraction(0), Fraction(1, 4), voice=1)]
    out = humanise(melody=0, notes=notes, base_velocity={0: 64, 1: 64}, profile=profile,
                   metre=_METRE, tempo_bpm=_TEMPO, bar_length=_BAR, phrases=_one_phrase(0.25),
                   thematic_spans=thematic_spans, intensity=1.0)
    return {n.voice: n.velocity for n in out}


def check_the_melody_leads_where_no_material_is_thematic() -> None:
    by_voice = _melody_probe([])
    assert by_voice[0] > by_voice[1]


def check_no_fixed_melody_lead_where_a_subject_travels() -> None:
    """MUST-REJECT the old behaviour: a piece marking thematic material gives the melody part no lead."""
    by_voice = _melody_probe([(0.0, 0.25)])
    assert by_voice[0] == by_voice[1]
