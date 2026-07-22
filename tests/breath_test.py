# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Breath enforcement (playability.breath): a wind voice releases a note early to
open a rest wherever a gapless run would overrun its instrument's breath_unit; a
non-breathing voice (keyboard, bowed string) is untouched. The Scoring is built
from the real instrument files (recorder_alto breathes; viol_bass does not), so
these also exercise the YAML -> Instrument -> VoiceCapability -> breath chain."""

from fractions import Fraction

from common.domain import Note
from driver_scoring import scoring_from_instrumentation
from playability.breath import apply_breaths

_RECORDER_PITCH: int = 72   # inside recorder_alto [65, 91]
_VIOL_PITCH: int = 48       # inside viol_bass [38, 72]


def _run(voice: int, pitch: int, *, count: int, dur: Fraction) -> list[Note]:
    """A contiguous (gapless) run of `count` notes of length `dur` from onset 0."""
    return [
        Note(pitch=pitch, onset=dur * i, duration=dur, voice=voice, degree=1)
        for i in range(count)
    ]


def _consort_scoring():
    """recorder_alto (voice 0, breathes) over viol_bass (voice 1, does not)."""
    return scoring_from_instrumentation(("recorder_alto", "viol_bass"))


def check_wind_run_over_breath_opens_a_breath() -> None:
    # recorder breath_unit = 2 whole notes. Ten contiguous quarter notes = 2.5
    # whole notes gapless, so exactly one breath must open: the note whose end
    # sits at the 2-whole-note boundary is released early.
    notes = _run(0, _RECORDER_PITCH, count=10, dur=Fraction(1, 4))
    out = apply_breaths(notes, _consort_scoring())
    assert len(out) == len(notes), "breath must not add or drop notes"
    shortened = [n for n in out if n.duration < Fraction(1, 4)]
    assert len(shortened) == 1, (
        f"exactly one breath expected in a 2.5-whole-note run, got "
        f"{[(str(n.onset), str(n.duration)) for n in shortened]}"
    )
    # The breath lands at the boundary: the eighth note that ends at onset 2.0
    # (the note starting at 1.75) is released early by an eighth.
    (breath_note,) = shortened
    assert breath_note.onset == Fraction(7, 4), breath_note.onset
    assert breath_note.duration == Fraction(1, 8), breath_note.duration


def check_onsets_never_move() -> None:
    notes = _run(0, _RECORDER_PITCH, count=12, dur=Fraction(1, 4))
    out = apply_breaths(notes, _consort_scoring())
    assert sorted(n.onset for n in out) == sorted(n.onset for n in notes), (
        "a breath releases a note early -- it must never move an onset"
    )


def check_non_breathing_voice_is_untouched() -> None:
    # The bowed viol never breathes: the same long run passes through verbatim.
    notes = _run(1, _VIOL_PITCH, count=10, dur=Fraction(1, 4))
    out = apply_breaths(notes, _consort_scoring())
    assert all(n.duration == Fraction(1, 4) for n in out), (
        "a non-wind voice must be returned byte-identical"
    )


def check_natural_rest_resets_the_run() -> None:
    # Two short runs (each under a breath) separated by a rest: the existing rest
    # IS a breath, so no note is shortened.
    first = _run(0, _RECORDER_PITCH, count=4, dur=Fraction(1, 4))     # 0 .. 1.0
    second = [
        Note(pitch=_RECORDER_PITCH, onset=Fraction(2) + Fraction(1, 4) * i,
             duration=Fraction(1, 4), voice=0, degree=1)
        for i in range(4)                                             # 2.0 .. 3.0
    ]
    out = apply_breaths(first + second, _consort_scoring())
    assert all(n.duration == Fraction(1, 4) for n in out), (
        "a natural rest already breathes -- no artificial breath is added"
    )


def check_over_long_note_breathes_at_its_end_not_mid_note() -> None:
    # A held note longer than a breath overruns at a point (time 2.0) that is
    # MID-NOTE -- no note boundary sits there, so the pass cannot open a gap
    # without re-articulating (which would recompose the line). It breathes at
    # the earliest boundary that permits it instead: the held note's end. The
    # following note starts a fresh run and is unchanged.
    held = Note(pitch=_RECORDER_PITCH, onset=Fraction(0), duration=Fraction(5, 2),
                voice=0, degree=1)                                    # 2.5 > breath 2
    after = Note(pitch=_RECORDER_PITCH, onset=Fraction(5, 2),
                 duration=Fraction(1, 4), voice=0, degree=1)
    out = apply_breaths([held, after], _consort_scoring())
    held_out = next(n for n in out if n.onset == Fraction(0))
    after_out = next(n for n in out if n.onset == Fraction(5, 2))
    assert held_out.duration == Fraction(5, 2) - Fraction(1, 8), (
        "the over-long note is released early to open a breath before the next"
    )
    assert after_out.duration == Fraction(1, 4), "the following note is unchanged"
