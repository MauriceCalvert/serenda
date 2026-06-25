"""Checks for abstract articulation labels (perf-render P3).

The label chooser (`articulation_label`) classifies a note from its analysis
context; the precedence is pinned (resolution/peak sing -> tenuto, a fast note
detaches -> staccato, a leap -> non_legato, the melody -> legato, else
non_legato). `humanise_with_labels` produces the same HumanisedNote list as
`humanise` (byte-identity) plus labels keyed by humanised onset tick. The driver
wires labels into VoiceCurves only for a keyswitch-mode target (None for the
keyboard byte-identity path)."""
from fractions import Fraction

from common.domain import Note
from driver import _build_render_curves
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
from humanisation.articulation import ARTICULATION_LABELS, articulation_label
from humanisation.engine import humanise_with_labels
from humanisation.target import load_target

_LONG: float = 1.0    # clearly not a fast note
_FAST: float = 0.05   # clearly below the fast-note threshold


def _ctx(is_resolution: bool = False, is_peak: bool = False,
         is_leap: bool = False, is_melody: bool = False) -> NoteContext:
    return NoteContext(
        phrase=PhraseContext(phrase_id=0, position_in_phrase=0.5,
                             distance_to_peak=0.0, is_phrase_boundary=False,
                             boundary_type="none"),
        metric=MetricContext(metric_weight=0.5, is_downbeat=False,
                             is_syncopation=False, beat_subdivision=4,
                             bar_position=0.25),
        harmonic=HarmonicContext(tension=0.0, is_resolution=is_resolution,
                                 is_prepared_dissonance=False, interval_class=0),
        melodic=MelodicContext(interval_from_previous=0, is_leap=is_leap,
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


def check_melody_is_legato() -> None:
    assert articulation_label(note=_note(_LONG), ctx=_ctx(is_melody=True)) == "legato"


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
# humanise_with_labels: identical notes + labels keyed by humanised onset tick.
# ---------------------------------------------------------------------------


def _two_voice_notes() -> list[Note]:
    return [
        Note(pitch=72, onset=Fraction(0), duration=Fraction(1, 2), voice=0, degree=1),
        Note(pitch=74, onset=Fraction(1, 2), duration=Fraction(1, 16), voice=0, degree=1),
        Note(pitch=48, onset=Fraction(0), duration=Fraction(1), voice=1, degree=1),
    ]


def check_humanise_with_labels_matches_humanise() -> None:
    notes = _two_voice_notes()
    profile = load_profile(instrument="harpsichord", style="baroque")
    kwargs = dict(base_velocity={0: 70, 1: 60}, profile=profile, metre=(4, 4),
                  tempo_bpm=96, bar_length=Fraction(1),
                  phrases=[PhraseSpan(start=0.0, end=1.0, is_cadential=True)],
                  intensity=0.35)
    plain = humanise(notes=notes, **kwargs)
    labelled, labels = humanise_with_labels(notes=notes, **kwargs)
    assert plain == labelled, "humanise_with_labels must not change the notes"
    assert labels, "labels must be produced"
    assert all(isinstance(tick, int) for voice in labels.values() for tick in voice), (
        "labels must be keyed by integer MIDI ticks"
    )


# ---------------------------------------------------------------------------
# Driver wiring: labels reach VoiceCurves only for a keyswitch-mode target.
# ---------------------------------------------------------------------------


def _events() -> list[_Event]:
    return [_Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=60,
                   channel=0, velocity=80)]


def check_build_render_curves_wires_labels_for_keyswitch_target() -> None:
    rc = _build_render_curves(
        target=load_target("sine_baroque"), events=_events(),
        labels_by_voice={0: {0: "staccato"}})
    assert rc is not None and 0 in rc
    assert rc[0].articulation == {0: "staccato"}
    assert rc[0].dynamic is not None   # sine is cc-mode -> a dynamic curve too


def check_build_render_curves_none_for_velocity_target() -> None:
    # The keyboard byte-identity path: no curves/labels even when labels exist.
    assert _build_render_curves(
        target=load_target("pianoteq_harpsichord"), events=_events(),
        labels_by_voice={0: {0: "staccato"}}) is None


def check_build_render_curves_none_for_no_target() -> None:
    assert _build_render_curves(
        target=None, events=_events(), labels_by_voice={}) is None
