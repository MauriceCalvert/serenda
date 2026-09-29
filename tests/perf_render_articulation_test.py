"""Checks for abstract articulation labels (perf-render P3).

The label chooser (`articulation_label`) classifies a note from its analysis
context; the precedence is pinned (resolution/peak sing -> tenuto, a fast note
detaches -> staccato, a leap -> non_legato, the melody -> legato, else
non_legato). `humanise_with_labels` produces the same HumanisedNote list as
`humanise` (byte-identity) plus labels keyed by humanised onset tick. The driver
wires labels into VoiceCurves on every path, and a dynamic curve only for a voice
whose dialect (its instrument mix's target) is cc-mode (None for the keyboard
byte-identity path)."""
from fractions import Fraction

from common.domain import Note
from driver import _build_render_curves, _expand_reprise_labels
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
                             bar_position=0.25),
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
    plain = humanise(melody=0, notes=notes, **kwargs)
    labelled, labels = humanise_with_labels(notes=notes, melody=0, **kwargs)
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


def _dialect(target: str, keyswitch: dict[str, int] | None = None) -> InstrumentMix:
    return InstrumentMix(name=f"probe_{target}", target=load_target(target), keyswitch=keyswitch or {})


_SINE: InstrumentMix = _dialect("sine_baroque", {"legato": 24, "tenuto": 24, "non_legato": 24, "staccato": 26})


def check_build_render_curves_wires_labels_for_keyswitch_target() -> None:
    rc = _build_render_curves(
        dialects=(_SINE,), events=_events(),
        labels_by_voice={0: {0: "staccato"}})
    assert rc is not None and 0 in rc
    assert rc[0].articulation == {0: "staccato"}
    assert rc[0].dynamic is not None   # sine is cc-mode -> a dynamic curve too


def check_build_render_curves_carries_labels_for_velocity_target() -> None:
    # Played-length (the mix fill) is a note-length change, not a keyswitch, so a
    # velocity/duration target still carries its articulation labels -- they drive
    # the fill when an consort mix is present -- but emits NO dynamic CC curve
    # (operator 2026-07-09).
    rc = _build_render_curves(
        dialects=(_dialect("pianoteq_harpsichord"),), events=_events(),
        labels_by_voice={0: {0: "staccato"}})
    assert rc is not None and rc[0].articulation == {0: "staccato"}
    assert rc[0].dynamic is None, "a velocity/duration target emits no dynamic CC"


def check_build_render_curves_carries_labels_even_with_no_dialect() -> None:
    # The consort-less path: labels still ride; no dynamic CC.
    rc = _build_render_curves(
        dialects=None, events=_events(), labels_by_voice={0: {0: "staccato"}})
    assert rc is not None and rc[0].articulation == {0: "staccato"}
    assert rc[0].dynamic is None


def check_build_render_curves_none_when_nothing_to_carry() -> None:
    # No labels and no dynamic curve -> nothing for the writer: the bare keyboard
    # corpus path (byte-identical).
    assert _build_render_curves(
        dialects=None, events=_events(), labels_by_voice={}) is None


def check_build_render_curves_builds_a_curve_per_cc_voice_only() -> None:
    """MUST-REJECT the old piece-global dialect: a curve for a VCSL voice became a CC1 it ignores. A
    cc voice beside a velocity voice gets its curve; the velocity voice gets its labels alone."""
    events = _events() + [_Event(onset=Fraction(0), duration=Fraction(1, 2), pitch=48, channel=1, velocity=70)]
    rc = _build_render_curves(dialects=(_SINE, _dialect("vcsl")), events=events,
                              labels_by_voice={0: {0: "staccato"}, 1: {0: "legato"}})
    assert rc is not None and rc[0].dynamic is not None
    assert rc[1].dynamic is None and rc[1].articulation == {0: "legato"}


# ---------------------------------------------------------------------------
# Reprise label remap: a keyswitch survives onto every repeated note (the HIGH
# review fix). A label keyed by a pre-reprise tick must be re-keyed to each of
# its post-reprise ticks, exactly as _expand_reprises remaps the event.
# ---------------------------------------------------------------------------


def check_reprise_labels_follow_the_repeat() -> None:
    # Binary form A A B B: A = bars 1-2 ([0,2) whole), B = bars 3-4 ([2,4)).
    bar: Fraction = Fraction(1)
    labels = {0: {0: "legato", 2 * 1920: "staccato"}}   # one note in A, one in B
    out = _expand_reprise_labels(
        labels_by_voice=labels, reprises=[(1, 2), (3, 4)], bar_length=bar)
    assert out[0] == {
        0: "legato",          # A, first pass
        2 * 1920: "legato",   # A, repeat
        4 * 1920: "staccato",  # B, first pass
        6 * 1920: "staccato",  # B, repeat
    }, f"reprise labels did not follow the repeat: {out[0]}"


def check_reprise_labels_noop_without_reprises() -> None:
    labels = {0: {0: "legato"}}
    assert _expand_reprise_labels(
        labels_by_voice=labels, reprises=[], bar_length=Fraction(1)) is labels
