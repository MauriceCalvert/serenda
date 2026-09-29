"""Checks for abstract articulation labels (perf-render P3).

The label chooser (`articulation_label`) classifies a note from its analysis
context; the precedence is pinned (resolution/peak sing -> tenuto, a fast note
detaches -> staccato, a leap -> non_legato, the melody -> legato, else
non_legato). `humanise_with_articulation` produces the same HumanisedNote list as
`humanise` (byte-identity) plus one NoteArticulation record per note keyed by humanised
onset tick. The driver wires the records into VoiceCurves on every path -- all voices or
none -- and a dynamic curve only for a voice whose dialect (its instrument mix's target) is
cc-mode (None for the keyboard byte-identity path). A reprise with records is refused
(driver_reprise: a record's written rest is the page's, not the repeat's)."""
from fractions import Fraction

import pytest

from common.constants import ARTICULATION_LABELS
from common.domain import Note
from driver import _build_render_curves, _expand_reprise_articulation
from exordium.exordium_writer import _Event
from humanisation import humanise, load_profile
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
from humanisation.articulation import articulation_label
from humanisation.engine import humanise_with_articulation
from humanisation.target import NoteArticulation
from humanisation.target_loader import load_target
from mix.instrument_mix import InstrumentMix

_LONG: float = 1.0    # clearly not a fast note
_FAST: float = 0.05   # clearly below the fast-note threshold


def _ctx(is_resolution: bool = False, is_peak: bool = False,
         is_leap: bool = False, is_melody: bool = False,
         interval: int = 0, position: float = 0.5) -> NoteContext:
    return NoteContext(
        phrase=PhraseContext(phrase_id=0, position_in_phrase=position,
                             distance_to_peak=0.0, is_phrase_boundary=False,
                             boundary_type="none"),
        metric=MetricContext(metric_weight=0.5, is_downbeat=False,
                             is_syncopation=False, beat_subdivision=4,
                             bar_position=0.25, grid_mean_weight=0.5),
        harmonic=HarmonicContext(tension=0.0, is_resolution=is_resolution,
                                 is_prepared_dissonance=False, interval_class=0),
        melodic=MelodicContext(interval_from_previous=interval, is_leap=is_leap,
                               is_peak=is_peak, is_trough=False,
                               contour_direction=0),
        voice=VoiceContext(is_melody=is_melody, is_thematic=False,
                           activity_ratio=1.0, voice_id=0),
    )


def _note(duration: float) -> PerfNote:
    return PerfNote(index=0, pitch=60, onset=0.0, duration=duration, voice=0,
                    velocity=70, is_thematic=False)


def check_resolution_is_tenuto() -> None:
    assert articulation_label(note=_note(_LONG), ctx=_ctx(is_resolution=True)) == "tenuto"


def check_peak_is_tenuto() -> None:
    assert articulation_label(note=_note(_LONG), ctx=_ctx(is_peak=True)) == "tenuto"


def check_fast_note_is_staccato() -> None:
    assert articulation_label(note=_note(_FAST), ctx=_ctx()) == "staccato"


def check_leap_is_non_legato() -> None:
    assert articulation_label(note=_note(_LONG), ctx=_ctx(is_leap=True)) == "non_legato"


def check_melody_slurs_stepwise_mid_phrase() -> None:
    # The melody slurs ONLY on a stepwise move inside the phrase.
    assert articulation_label(
        note=_note(_LONG),
        ctx=_ctx(is_melody=True, interval=2, position=0.5)) == "legato"


def check_melody_attacks_at_phrase_start() -> None:
    # A fresh phrase start re-attacks (the line breathes, not one unbroken slur).
    assert articulation_label(
        note=_note(_LONG),
        ctx=_ctx(is_melody=True, interval=2, position=0.0)) == "non_legato"


def check_melody_repeated_note_attacks() -> None:
    # A repeated pitch (interval 0) cannot slur -- it re-attacks.
    assert articulation_label(
        note=_note(_LONG),
        ctx=_ctx(is_melody=True, interval=0, position=0.5)) == "non_legato"


def check_default_is_non_legato() -> None:
    assert articulation_label(note=_note(_LONG), ctx=_ctx()) == "non_legato"


def check_resolution_beats_fast() -> None:
    # Precedence: a fast cadential resolution still sings (tenuto), not staccato.
    assert articulation_label(note=_note(_FAST), ctx=_ctx(is_resolution=True)) == "tenuto"


def check_fast_beats_melody() -> None:
    # A fast melody note detaches (staccato) -- agreeing with the duration gate,
    # which caps a fast note below the melody legato lengthening.
    assert articulation_label(note=_note(_FAST), ctx=_ctx(is_melody=True)) == "staccato"


def check_every_label_is_known() -> None:
    for ctx in (_ctx(is_resolution=True), _ctx(is_peak=True), _ctx(is_leap=True),
                _ctx(is_melody=True), _ctx()):
        assert articulation_label(note=_note(_LONG), ctx=ctx) in ARTICULATION_LABELS
    assert articulation_label(note=_note(_FAST), ctx=_ctx()) in ARTICULATION_LABELS


# ---------------------------------------------------------------------------
# humanise_with_articulation: identical notes + records keyed by humanised onset tick.
# ---------------------------------------------------------------------------


def _two_voice_notes() -> list[Note]:
    return [
        Note(pitch=72, onset=Fraction(0), duration=Fraction(1, 2), voice=0, degree=1),
        Note(pitch=74, onset=Fraction(1, 2), duration=Fraction(1, 16), voice=0, degree=1),
        Note(pitch=48, onset=Fraction(0), duration=Fraction(1), voice=1, degree=1),
    ]


def check_humanise_with_articulation_matches_humanise() -> None:
    notes = _two_voice_notes()
    profile = load_profile(instrument="harpsichord", style="baroque")
    kwargs = dict(base_velocity={0: 70, 1: 60}, profile=profile, metre=(4, 4),
                  tempo_bpm=96, bar_length=Fraction(1),
                  phrases=[PhraseSpan(start=0.0, end=1.0, is_cadential=True)],
                  intensity=0.35)
    plain = humanise(melody=0, notes=notes, **kwargs)
    labelled, records = humanise_with_articulation(notes=notes, melody=0, **kwargs)
    assert plain == labelled, "humanise_with_articulation must not change the notes"
    assert records, "records must be produced"
    assert all(isinstance(tick, int) and isinstance(record, NoteArticulation)
               for voice in records.values() for tick, record in voice.items()), (
        "records must be NoteArticulation keyed by integer MIDI ticks"
    )


# ---------------------------------------------------------------------------
# Driver wiring: records reach VoiceCurves on every path; a curve only for a cc voice.
# ---------------------------------------------------------------------------


def _events() -> list[_Event]:
    return [_Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=60,
                   channel=0, velocity=80)]


def _record(label: str) -> NoteArticulation:
    return NoteArticulation(label=label, shaping=Fraction(1), rest_follows=True)


def _dialect(target: str, keyswitch: dict[str, int] | None = None) -> InstrumentMix:
    return InstrumentMix(name=f"probe_{target}", target=load_target(target), keyswitch=keyswitch or {})


_SINE: InstrumentMix = _dialect("sine_baroque", {"legato": 24, "tenuto": 24, "non_legato": 24, "staccato": 26})


def check_build_render_curves_wires_labels_for_keyswitch_target() -> None:
    rc = _build_render_curves(
        dialects=(_SINE,), events=_events(),
        articulation_by_voice={0: {0: _record("staccato")}})
    assert rc is not None and 0 in rc
    assert rc[0].articulation == {0: _record("staccato")}
    assert rc[0].dynamic is not None   # sine is cc-mode -> a dynamic curve too


def check_build_render_curves_carries_labels_for_velocity_target() -> None:
    # Played-length (the mix fill) is a note-length change, not a keyswitch, so a
    # velocity/duration target still carries its articulation labels -- they drive
    # the fill when an consort mix is present -- but emits NO dynamic CC curve
    # (operator 2026-07-09).
    rc = _build_render_curves(
        dialects=(_dialect("pianoteq_harpsichord"),), events=_events(),
        articulation_by_voice={0: {0: _record("staccato")}})
    assert rc is not None and rc[0].articulation == {0: _record("staccato")}
    assert rc[0].dynamic is None, "a velocity/duration target emits no dynamic CC"


def check_build_render_curves_carries_labels_even_with_no_dialect() -> None:
    # The consort-less path: labels still ride; no dynamic CC.
    rc = _build_render_curves(
        dialects=None, events=_events(), articulation_by_voice={0: {0: _record("staccato")}})
    assert rc is not None and rc[0].articulation == {0: _record("staccato")}
    assert rc[0].dynamic is None


def check_build_render_curves_none_when_nothing_to_carry() -> None:
    # No labels and no dynamic curve -> nothing for the writer: the bare keyboard
    # corpus path (byte-identical).
    assert _build_render_curves(
        dialects=None, events=_events(), articulation_by_voice={}) is None


def check_build_render_curves_builds_a_curve_per_cc_voice_only() -> None:
    """MUST-REJECT the old piece-global dialect: a curve for a VCSL voice became a CC1 it ignores. A
    cc voice beside a velocity voice gets its curve; the velocity voice gets its labels alone."""
    events = _events() + [_Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=48, channel=1, velocity=70)]
    rc = _build_render_curves(dialects=(_SINE, _dialect("vcsl")), events=events,
                              articulation_by_voice={0: {0: _record("staccato")}, 1: {0: _record("legato")}})
    assert rc is not None and rc[0].dynamic is not None
    assert rc[1].dynamic is None and rc[1].articulation == {0: _record("legato")}


def check_build_render_curves_refuses_records_missing_a_voice() -> None:
    """MUST-REJECT: records for voice 0 only while voice 1 sounds. The old `labels_by_voice.get(voice, {})`
    left voice 1 silently unphrased and unarmed; the records name every sounding voice or none."""
    events = _events() + [_Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=48, channel=1, velocity=70)]
    with pytest.raises(AssertionError, match="a record for every note it plays, or none"):
        _build_render_curves(dialects=None, events=events, articulation_by_voice={0: {0: _record("staccato")}})


def check_build_render_curves_accepts_no_records_at_all() -> None:
    """HOLD: the explicit absence (IdentityHumaniser) passes -- no voice is phrased or armed."""
    events = _events() + [_Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=48, channel=1, velocity=70)]
    assert _build_render_curves(dialects=None, events=events, articulation_by_voice={}) is None


# ---------------------------------------------------------------------------
# Reprises: the records are refused across a repeat (a record's rest_follows is the
# written score's, and a repeat changes what follows each first pass's last note).
# ---------------------------------------------------------------------------


def check_reprise_articulation_noop_without_reprises() -> None:
    records = {0: {0: _record("legato")}}
    assert _expand_reprise_articulation(articulation_by_voice=records, reprises=[]) is records


def check_reprise_with_records_is_refused() -> None:
    """MUST-REJECT: the remap that carried bare labels through a repeat would carry a first pass's
    last note's rest_follows from the page, where the performance repeats instead."""
    with pytest.raises(AssertionError, match="Expand the written notes through the reprise"):
        _expand_reprise_articulation(
            articulation_by_voice={0: {0: _record("legato")}}, reprises=[(1, 2), (3, 4)])


def check_reprise_without_records_passes() -> None:
    """HOLD: an IdentityHumaniser render (no records) may reprise."""
    assert _expand_reprise_articulation(articulation_by_voice={}, reprises=[(1, 2)]) == {}
