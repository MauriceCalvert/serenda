"""Checks for the per-note articulation record (the Philharmonia cello landing, phase A, 2026-09-29;
the ported #0487 and #0488; render_mix.md section 5.1).

The humaniser hands the render one `NoteArticulation` per note: its label, its SHAPING -- the
player's gate over the gate at the note's reference context (the mean weight over its own written
grid, no phrase end, no leap; what the label already says kept, so it cancels) -- and whether a
WRITTEN rest follows it. Pinned here: the shaping's arithmetic and its cancellations, the bar mean it
keeps, the written rest read from the score (a chord by its longest member) and blind to the
performed gate, full coverage of the performed notes, and the record's own refusals.
"""
import dataclasses
from fractions import Fraction

import pytest

from common.domain import Note
from humanisation import load_profile
from humanisation.analysis import (
    HarmonicContext,
    MelodicContext,
    MetricContext,
    NoteContext,
    PerfNote,
    PhraseContext,
    PhraseSpan,
    VoiceContext,
)
from humanisation.analysis_metric import analyze_metric
from humanisation.articulation import gate_shaping
from humanisation.engine import _written_rest_follows, humanise_with_articulation
from humanisation.profile import ArticulationProfile
from humanisation.target import NoteArticulation, VoiceCurves

# The cantabile gate numbers as a fixture of their own, so a retune of the style never moves these.
_CANTABILE = ArticulationProfile(
    default_gate=0.66, legato_gate=1.0, staccato_gate=0.42, phrase_end_gate=0.80,
    fast_passage_gate=0.70, notes_inegales_ratio=0.0, notes_inegales_threshold=0.125,
    metric_articulation=0.55, melody_legato=1.28)
_SEMIQUAVER_MEAN_3_4: float = 3.1 / 12   # 1 + 0.4 + 0.5 + 3 x 0.2 + 6 x 0.1, over 12
_FAST: PerfNote = PerfNote(index=0, pitch=60, onset=0.0, duration=0.0625, voice=0, velocity=70,
                           is_thematic=False)


def _ctx(weight: float, grid_mean: float = _SEMIQUAVER_MEAN_3_4, *, boundary: bool = False,
         leap: bool = False, peak: bool = False, resolution: bool = False, melody: bool = True) -> NoteContext:
    return NoteContext(
        phrase=PhraseContext(phrase_id=0, position_in_phrase=0.5, distance_to_peak=0.0,
                             is_phrase_boundary=boundary, boundary_type="breath" if boundary else "none"),
        metric=MetricContext(metric_weight=weight, is_downbeat=weight == 1.0, is_syncopation=False,
                             beat_subdivision=16, bar_position=0.0, grid_mean_weight=grid_mean),
        harmonic=HarmonicContext(tension=0.0, is_resolution=resolution, is_prepared_dissonance=False,
                                 interval_class=0),
        melodic=MelodicContext(interval_from_previous=5 if leap else 2, is_leap=leap, is_peak=peak,
                               is_trough=False, contour_direction=1),
        voice=VoiceContext(is_melody=melody, is_thematic=False, activity_ratio=1.0, voice_id=0),
    )


def _shaping(ctx: NoteContext, intensity: float = 0.4) -> float:
    return gate_shaping(note=_FAST, ctx=ctx, profile=_CANTABILE, intensity=intensity)


def check_shaping_is_one_at_the_reference() -> None:
    """A note on its own grid's mean weight, mid-phrase, by step, plays its label's fill exactly."""
    assert _shaping(_ctx(_SEMIQUAVER_MEAN_3_4)) == pytest.approx(1.0)


def check_shaping_lifts_a_weak_beat_and_lengthens_a_strong_one() -> None:
    """The cantabile melody semiquaver at intensity 0.4 (prediction.md): gate 0.7706 on a weak 16th, 0.88
    on the downbeat (the fast clamp), against 0.8001 at the grid mean -> 0.9632 and 1.0999."""
    assert _shaping(_ctx(0.1)) == pytest.approx(0.9632, abs=1e-4)
    assert _shaping(_ctx(1.0)) == pytest.approx(1.0999, abs=1e-4)


def check_shaping_breathes_at_a_phrase_end() -> None:
    assert _shaping(_ctx(0.1, boundary=True)) < _shaping(_ctx(0.1))


def check_shaping_detaches_a_leap() -> None:
    """No fill encodes a leap, so the player's leap gate (0.95) reaches the render: a leap plays shorter
    than the step on the same beat."""
    assert _shaping(_ctx(0.1, leap=True)) == pytest.approx(0.9526, abs=1e-4)
    assert _shaping(_ctx(0.1, leap=True)) < _shaping(_ctx(0.1))


def check_shaping_is_one_at_zero_intensity() -> None:
    for ctx in (_ctx(0.1), _ctx(1.0), _ctx(0.2, boundary=True, leap=True)):
        assert _shaping(ctx, intensity=0.0) == 1.0


def check_shaping_cancels_what_the_label_says() -> None:
    """A tenuto (a peak or a resolution) floors both gates at the same value, on a weak beat and with a
    leap alike: its shaping is exactly 1, the tenuto fill plays as authored."""
    assert _shaping(_ctx(0.1, peak=True)) == 1.0
    assert _shaping(_ctx(0.1, resolution=True, leap=True)) == 1.0


def check_a_bar_of_one_value_keeps_the_fill_mean() -> None:
    """Why the reference is the MEAN weight: with no clamp in the way (a non-melody harpsichord
    semiquaver, fast gate 0.98 above every gate) the gate is affine in the weight, so over a full bar of
    one value the shaping averages exactly 1 -- the label's fill keeps the mean the ear tuned."""
    profile: ArticulationProfile = load_profile(instrument="harpsichord", style="baroque").articulation
    notes = [PerfNote(index=i, pitch=60, onset=i / 16, duration=1 / 16, voice=1, velocity=70, is_thematic=False)
             for i in range(16)]
    shapings: list[float] = []
    for note, metric in zip(notes, analyze_metric(notes, "4/4", 1.0)):
        ctx = dataclasses.replace(_ctx(0.0, melody=False), metric=metric)
        shapings.append(gate_shaping(note=note, ctx=ctx, profile=profile, intensity=0.4))
    assert sum(shapings) / len(shapings) == pytest.approx(1.0, abs=1e-12)
    assert max(shapings) > 1.0 > min(shapings), "the downbeat lands longer, the weak 16ths lift"


# --- the written rest (the ported #0487) --------------------------------------


def _n(onset: Fraction, duration: Fraction, voice: int = 0, pitch: int = 60) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1)


def check_rest_follows_reads_the_score() -> None:
    q: Fraction = Fraction(1, 4)
    assert _written_rest_follows([_n(Fraction(0), Fraction(1, 8)), _n(q, q)]) == [True, True], (
        "a written rest after the first note; the voice's last note ends the voice")
    assert _written_rest_follows([_n(Fraction(0), q), _n(q, q)]) == [False, True], "contiguous"
    # A double stop: its members agree, by the chord's LONGEST member.
    assert _written_rest_follows(
        [_n(Fraction(0), q), _n(Fraction(0), Fraction(1, 8), pitch=64), _n(q, q)]) == [False, False, True]
    assert _written_rest_follows(
        [_n(Fraction(0), Fraction(1, 8)), _n(Fraction(0), Fraction(1, 8), pitch=64), _n(q, q)]) == [True, True, True]
    # Voices are independent: a held bass under a moving line ends ITS voice.
    assert _written_rest_follows([_n(Fraction(0), q), _n(q, q), _n(Fraction(0), Fraction(1, 2), voice=1)]) == [
        False, True, True]


def _cello_run(intensity: float) -> tuple[list, dict[int, NoteArticulation]]:
    """A contiguous semiquaver run (no written rest) humanised as cello/cantabile."""
    pitches: list[int] = [48, 55, 62, 57, 53, 60, 64, 60, 55, 50, 57, 62, 48]
    notes = [_n(i * Fraction(1, 16), Fraction(1, 16), pitch=p) for i, p in enumerate(pitches)]
    performed, records = humanise_with_articulation(
        notes=notes, base_velocity={0: 80}, profile=load_profile(instrument="cello", style="cantabile"),
        metre=(3, 4), tempo_bpm=59, bar_length=Fraction(3, 4),
        phrases=[PhraseSpan(start=0.0, end=float(len(pitches)) / 16, is_cadential=True)],
        intensity=intensity, melody=0)
    return performed, records[0]


def check_rest_follows_is_blind_to_the_performed_gate() -> None:
    """MUST-REJECT #0487: at intensity 1 the player gates the weak semiquavers far below 0.7 of their gap,
    which the old gap test (`gap_after > 0.3 x inter`) read as rests. The records say no rest is written
    anywhere but after the last note."""
    performed, records = _cello_run(1.0)
    ordered = sorted(performed, key=lambda n: n.onset)
    rests: list[bool] = [records[int(n.onset * 1920)].rest_follows for n in ordered]
    assert rests == [False] * (len(ordered) - 1) + [True], rests
    old_test: list[bool] = [b.onset - (a.onset + a.duration) > Fraction(3, 10) * (b.onset - a.onset)
                            for a, b in zip(ordered, ordered[1:])]
    assert any(old_test), "the fixture must really exercise the defect: some gated note read as a rest"


def check_every_performed_note_carries_its_articulation() -> None:
    """Coverage: one record per performed note, keyed by (voice, humanised onset tick) -- a chord's
    members share one (the writer phrases the chord through one member)."""
    notes = [_n(Fraction(0), Fraction(1, 4)), _n(Fraction(0), Fraction(1, 4), pitch=64),
             _n(Fraction(1, 4), Fraction(1, 4)), _n(Fraction(0), Fraction(1, 2), voice=1, pitch=48)]
    performed, records = humanise_with_articulation(
        notes=notes, base_velocity={0: 80, 1: 70}, profile=load_profile(instrument="harpsichord", style="baroque"),
        metre=(4, 4), tempo_bpm=96, bar_length=Fraction(1),
        phrases=[PhraseSpan(start=0.0, end=1.0, is_cadential=True)], intensity=0.4, melody=0)
    keys: set[tuple[int, int]] = {(v, tick) for v, voice in records.items() for tick in voice}
    assert keys == {(n.voice, int(n.onset * 1920)) for n in performed}


def check_shaping_is_one_when_articulation_is_disabled() -> None:
    """A profile that applies no articulation gate leaves every fill as authored: shaping 1 throughout."""
    profile = load_profile(instrument="cello", style="cantabile")
    ungated = dataclasses.replace(profile, enabled_models=("timing", "dynamics"))
    notes = [_n(i * Fraction(1, 16), Fraction(1, 16), pitch=57 + i) for i in range(12)]
    _performed, records = humanise_with_articulation(
        notes=notes, base_velocity={0: 80}, profile=ungated, metre=(3, 4), tempo_bpm=59,
        bar_length=Fraction(3, 4), phrases=[PhraseSpan(start=0.0, end=0.75, is_cadential=True)],
        intensity=0.4, melody=0)
    assert {record.shaping for record in records[0].values()} == {Fraction(1)}


# --- the record's own refusals ---------------------------------------------------


def check_note_articulation_rejects() -> None:
    """MUST-REJECT: a label outside the set, a zero or negative shaping, a float shaping (not exact to the
    tick), a rest_follows that is not a bool."""
    for kwargs in ({"label": "portato"}, {"shaping": Fraction(0)}, {"shaping": Fraction(-1, 2)},
                   {"shaping": 0.9}, {"rest_follows": 1}):
        with pytest.raises(AssertionError):
            NoteArticulation(**{"label": "staccato", "shaping": Fraction(1), "rest_follows": False, **kwargs})
    assert NoteArticulation(label="staccato", shaping=Fraction(11, 10), rest_follows=False).shaping > 1


def check_voice_curves_rejects_a_bare_label() -> None:
    """MUST-REJECT: the pre-2026-09-29 shape, a tick mapped to a bare label string."""
    with pytest.raises(AssertionError, match="never bare labels"):
        VoiceCurves(articulation={0: "staccato"})  # type: ignore[dict-item]


def check_note_at_refuses_a_missing_tick() -> None:
    """MUST-REJECT: a tick with no record is refused, never a default."""
    curves = VoiceCurves(articulation={0: NoteArticulation(label="legato", shaping=Fraction(1), rest_follows=True)})
    assert curves.note_at(0).label == "legato"
    with pytest.raises(AssertionError, match="no articulation record at tick 480"):
        curves.note_at(480)


def check_voice_curves_rejects_a_key_that_is_not_a_tick() -> None:
    """MUST-REJECT: the map is keyed by the integer onset tick; a string (a JSON round-trip) or a bool is
    refused."""
    record = NoteArticulation(label="legato", shaping=Fraction(1), rest_follows=True)
    for key in ("0", True):
        with pytest.raises(AssertionError, match="never bare labels"):
            VoiceCurves(articulation={key: record})  # type: ignore[dict-item]
