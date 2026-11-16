# Degree convention: 1-based (tonic=1, leading tone=7)
# Duration convention: whole-note units (Fraction(1,4) = crotchet)

"""Breath enforcement (playability.breath): a wind voice releases a note early to
open a rest wherever a gapless run would overrun its instrument's breath_unit; a
non-breathing voice (keyboard, bowed string) is untouched. The Scoring is built
from the real instrument files (recorder_alto breathes; viol_bass does not), so
these also exercise the YAML -> Instrument -> VoiceCapability -> breath chain."""

from fractions import Fraction

import pytest

from common.domain import Note
from common.testing.scoring_builders import a_lines_scoring
from playability.breath import _release_early, apply_breaths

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
    return a_lines_scoring(stems=("recorder_alto", "viol_bass"))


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


_S16: Fraction = Fraction(1, 16)


def check_a_breath_never_halves_a_sixteenth() -> None:
    """The stumble (Bob, trio seed 2 bar 31): an eighth, then semiquavers past the 2-whole breath. The breath is taken
    on the EIGHTH (a sixteenth note and a sixteenth rest), never by halving the sixteenth before the overrun."""
    eighth = Note(pitch=_RECORDER_PITCH, onset=Fraction(0), duration=Fraction(1, 8), voice=0, degree=1)
    run = [Note(pitch=_RECORDER_PITCH, onset=Fraction(1, 8) + _S16 * i, duration=_S16, voice=0, degree=1)
           for i in range(40)]                                       # 0 .. 2.625 gapless
    out = apply_breaths([eighth, *run], _consort_scoring())
    assert all(n.duration >= _S16 for n in out), sorted({str(n.duration) for n in out})
    assert next(n for n in out if n.onset == 0).duration == _S16, "the breath is the eighth's second half"


def check_a_run_of_sixteenths_with_nothing_to_breathe_on_is_kept_whole() -> None:
    """His R9 (2026-10-06): nothing to carry the breath, so no breath -- every semiquaver sounds, none deleted."""
    run = _run(0, _RECORDER_PITCH, count=40, dur=_S16)               # 2.5 whole notes gapless
    assert apply_breaths(run, _consort_scoring()) == run


def check_the_breath_waits_for_the_next_note_that_can_carry_it() -> None:
    """R9: past the overrun the run reaches a quaver; the breath is taken there (a semiquaver and a semiquaver rest),
    and no semiquaver is deleted or halved."""
    run = _run(0, _RECORDER_PITCH, count=36, dur=_S16)               # 0 .. 2.25, past the 2-whole breath
    quaver = Note(pitch=_RECORDER_PITCH, onset=Fraction(9, 4), duration=Fraction(1, 8), voice=0, degree=1)
    tail = [Note(pitch=_RECORDER_PITCH, onset=Fraction(19, 8) + _S16 * i, duration=_S16, voice=0, degree=1)
            for i in range(4)]
    out = apply_breaths([*run, quaver, *tail], _consort_scoring())
    assert len(out) == len(run) + 1 + len(tail), "no note is deleted"
    assert next(n for n in out if n.onset == Fraction(9, 4)).duration == _S16, "the quaver carries the breath"
    assert all(n.duration == _S16 for n in out if n.onset != Fraction(9, 4))


def check_a_breath_is_never_released_from_a_sixteenth() -> None:
    """REJECT: releasing a sixteenth early is the stumble itself."""
    with pytest.raises(AssertionError, match="never taken from"):
        _release_early(Note(pitch=_RECORDER_PITCH, onset=Fraction(0), duration=_S16, voice=0, degree=1))


def check_the_breath_is_taken_after_the_runs_longest_note() -> None:
    """A crotchet early in the run and a quaver late: the player breathes after the crotchet (a quaver rest), not by
    clipping the quaver in the figure (Bob: "could have breathed on the long note just before")."""
    crotchet = Note(pitch=_RECORDER_PITCH, onset=Fraction(0), duration=Fraction(1, 4), voice=0, degree=1)
    run = [Note(pitch=_RECORDER_PITCH, onset=Fraction(1, 4) + _S16 * i, duration=_S16, voice=0, degree=1)
           for i in range(24)]                                       # 0.25 .. 1.75
    quaver = Note(pitch=_RECORDER_PITCH, onset=Fraction(7, 4), duration=Fraction(1, 8), voice=0, degree=1)
    tail = [Note(pitch=_RECORDER_PITCH, onset=Fraction(15, 8) + _S16 * i, duration=_S16, voice=0, degree=1)
            for i in range(4)]                                       # 1.875 .. 2.125: overruns at 2.0, once
    out = apply_breaths([crotchet, *run, quaver, *tail], _consort_scoring())
    assert next(n for n in out if n.onset == 0).duration == Fraction(1, 8), "the crotchet carries the breath"
    assert next(n for n in out if n.onset == Fraction(7, 4)).duration == Fraction(1, 8), "the quaver is untouched"


def check_a_breath_the_predicate_refuses_falls_to_the_next_carrier() -> None:
    # REJECT the best carrier: the predicate (the driver's checker read, driver_breath_admit) refuses the release at
    # 1.75, so the next-ranked carrier, the latest earlier crotchet, breathes instead; onsets never move.
    notes = _run(0, _RECORDER_PITCH, count=10, dur=Fraction(1, 4))
    out = apply_breaths(notes, _consort_scoring(), admits=lambda _stream, old, _new: old.onset != Fraction(7, 4))
    (breath,) = [n for n in out if n.duration < Fraction(1, 4)]
    assert breath.onset == Fraction(3, 2), breath.onset


def check_a_run_with_no_admitted_carrier_is_not_breathed() -> None:
    notes = _run(0, _RECORDER_PITCH, count=10, dur=Fraction(1, 4))
    assert apply_breaths(notes, _consort_scoring(), admits=lambda *_: False) == notes


def check_the_predicate_reads_the_whole_stream_with_the_note_in_it() -> None:
    notes = _run(0, _RECORDER_PITCH, count=10, dur=Fraction(1, 4)) + _run(1, _VIOL_PITCH, count=10, dur=Fraction(1, 4))
    seen: list[tuple[int, bool]] = []

    def admits(stream: list[Note], old: Note, _new: Note) -> bool:
        seen.append((len(stream), any(n is old for n in stream)))
        return True
    apply_breaths(notes, _consort_scoring(), admits=admits)
    assert seen == [(20, True)], seen
