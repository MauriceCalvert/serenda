"""checker.breath_report (with breath_report_stops and breath_report_arrival): the breath report, report mode.

The card's must-reports (the BR design's Build card BR.1, the ceiling verdict S3.2): a runner with no rest for over
66 s at crotchet = 59 is reported over the 65 s ceiling; every stretch past 30 s is listed with its excess; a planned
breath (a comma) whose release is shorter than a quaver and whose attack-free span is shorter than a felt beat is
reported MISSED, one whose general hold lasts exactly one felt beat counts. Each interruption kind fires at its
threshold and not under it (falsifiable both ways), and the inputs the report refuses are refused with a message
naming the fix. Synthetic surfaces written by hand; E008: no past output is read.

Surfaces are (onset, duration, MIDI pitch) per voice in whole notes. At crotchet = 60 a whole note lasts 4 s.
"""
from fractions import Fraction

import pytest

from checker.breath_report import BREATH_REPORT_MODE, breath_report_line, measure_breath, surface_of
from common.domain import Note

F = Fraction
SEMI, QUAVER, CROTCHET = F(1, 16), F(1, 8), F(1, 4)
COMMON, COMPOUND = (4, 4), (6, 8)
UPPER, LOWER = (72, 74), (48,)


def _run(start: Fraction, end: Fraction, value: Fraction, pitches: tuple[int, ...]) -> list[tuple]:
    """Notes of *value* from *start* to *end*, cycling *pitches*: running motion, no rest."""
    count = int((end - start) / value)
    return [(start + i * value, value, pitches[i % len(pitches)]) for i in range(count)]


def _surface(upper: list[tuple], lower: list[tuple], end: Fraction) -> dict[int, tuple]:
    """Two voices, each closing on one note at *end* (the last attack)."""
    return {0: tuple(upper + [(end, F(1, 2), 72)]), 1: tuple(lower + [(end, F(1, 2), 48)])}


def _report(surface: dict, metre: tuple[int, int] = COMMON, tempo_bpm: int = 60, runner_by_bar=None,
            planned=()):
    return measure_breath(surface=surface, metre=metre, tempo_bpm=tempo_bpm, runner_by_bar=runner_by_bar,
                          planned=planned)


def _seconds(report) -> list[Fraction]:
    return [s.seconds for s in report.stretches]


# --- the card's must-reports ------------------------------------------------------------------------------------------

def check_a_runner_with_no_rest_past_66_s_at_59_is_reported_over_the_ceiling() -> None:
    """17 bars of semiquavers at crotchet = 59 over a steady crotchet bass: one stretch, 17 wholes = 4080/59 s."""
    surface = _surface(_run(F(0), F(17), SEMI, UPPER), _run(F(0), F(17), CROTCHET, LOWER), F(17))
    report = _report(surface, tempo_bpm=59)
    assert _seconds(report) == [F(4080, 59)] and report.stretches[0].seconds > 66
    line = breath_report_line(report)
    assert "longest 69.2 s = 17.0 bars = 68.0 crotchets, b1.1-b18.1" in line
    assert "b1.1-b18.1 69.2 s (+39.2 s, OVER 65 s)" in line


def check_every_stretch_past_30_s_is_listed_with_its_excess() -> None:
    """Three stretches broken by quaver rests in the runner: 35.5 s, 23.5 s, 36 s -- the first and last listed with
    their excess, the middle one not, none flagged over the ceiling."""
    upper = (_run(F(0), F(71, 8), SEMI, UPPER) + _run(F(9), F(119, 8), SEMI, UPPER)
             + _run(F(15), F(24), SEMI, UPPER))
    report = _report(_surface(upper, _run(F(0), F(24), CROTCHET, LOWER), F(24)))
    assert _seconds(report) == [F(71, 2), F(47, 2), F(36)]
    line = breath_report_line(report)
    assert "past 30 s: b1.1-b9.4.5 35.5 s (+5.5 s) | b16.1-b25.1 36.0 s (+6.0 s);" in line
    assert "b10.1-b15" not in line and "OVER" not in line


def _planned_breath(hold: Fraction, release: Fraction) -> dict:
    """Both voices land together before bar 3's barline (2 wholes), hold *hold* and release *release*; the motion
    resumes at the barline."""
    landing = F(2) - hold - release
    upper = _run(F(0), landing, SEMI, UPPER) + [(landing, hold, 72)] + _run(F(2), F(4), SEMI, UPPER)
    lower = _run(F(0), landing, SEMI, LOWER) + [(landing, hold, 48)] + _run(F(2), F(4), CROTCHET, LOWER)
    return _surface(upper, lower, F(4))


def check_a_general_hold_of_exactly_one_felt_beat_counts() -> None:
    """Land on beat 4, hold a dotted quaver, release a semiquaver: no attack for exactly one crotchet -- a general
    hold, so the planned breath is not missed, though its release is under a quaver."""
    report = _report(_planned_breath(hold=F(3, 16), release=SEMI), planned=[(2, F(7, 4), F(2))])
    assert report.missed == () and len(report.stretches) == 2
    assert breath_report_line(report).endswith("planned breaths 1, missed none")


def check_a_planned_breath_shorter_than_a_felt_beat_with_a_release_under_a_quaver_is_reported_missed() -> None:
    """The comma missed (the ceiling verdict's fixture): land, hold a quaver, release a semiquaver -- no attack for
    3/16 only, and a release shorter than a quaver: no interruption marks it, the motion runs through."""
    report = _report(_planned_breath(hold=QUAVER, release=SEMI), planned=[(2, F(29, 16), F(2))])
    assert report.missed == (2,) and len(report.stretches) == 1
    assert breath_report_line(report).endswith("planned breaths 1, missed b2")


def check_the_same_short_breath_with_a_quaver_release_counts() -> None:
    """Hold a semiquaver, release a quaver: the attack-free span is still under a felt beat, but the runner rests a
    quaver -- the breath counts."""
    report = _report(_planned_breath(hold=SEMI, release=QUAVER), planned=[(2, F(29, 16), F(2))])
    assert report.missed == () and len(report.stretches) == 2


# --- the runner rest: a quaver or more, in the runner --------------------------------------------------------------

def _rest_in(voice: int, rest: Fraction) -> dict:
    """Running semiquavers over crotchets; *voice* falls silent for *rest* before bar 3's downbeat (2 wholes)."""
    upper, lower = _run(F(0), F(4), SEMI, UPPER), _run(F(0), F(4), CROTCHET, LOWER)
    notes = upper if voice == 0 else lower
    last = max(i for i, n in enumerate(notes) if n[0] < F(2) - rest)
    notes[last] = (notes[last][0], F(2) - rest - notes[last][0], notes[last][2])
    del notes[last + 1:notes.index(next(n for n in notes if n[0] >= F(2)))]
    return _surface(upper, lower, F(4))


def check_a_runner_rest_of_exactly_a_quaver_interrupts() -> None:
    assert _seconds(_report(_rest_in(0, QUAVER))) == [F(15, 2), F(8)]


def check_a_runner_rest_of_a_semiquaver_does_not_interrupt() -> None:
    assert len(_report(_rest_in(0, SEMI)).stretches) == 1


def check_a_quaver_rest_in_a_voice_that_does_not_run_does_not_interrupt() -> None:
    """The lower voice attacks less than the upper, so the upper runs every bar: its rest is no breath..."""
    assert len(_report(_rest_in(1, QUAVER)).stretches) == 1


def check_the_plans_runner_decides_which_voice_runs() -> None:
    """...unless the plan seats the lower voice as the runner of the bar the rest starts in."""
    assert len(_report(_rest_in(1, QUAVER), runner_by_bar={1: 0, 2: 1, 3: 0, 4: 0}).stretches) == 2


# --- the general hold: a felt beat with no attack, the motion stopped ------------------------------------------------

def _gap(metre: tuple[int, int], gap: Fraction) -> dict:
    """Semiquavers in both voices for two bars, both hold *gap* from the next downbeat, then the motion resumes."""
    bl = F(metre[0], metre[1])
    upper = _run(F(0), 2 * bl, SEMI, UPPER) + [(2 * bl, gap, 72)] + _run(2 * bl + gap, 4 * bl, SEMI, UPPER)
    lower = _run(F(0), 2 * bl, SEMI, LOWER) + [(2 * bl, gap, 48)] + _run(2 * bl + gap, 4 * bl, SEMI, LOWER)
    return _surface(upper, lower, 4 * bl)


@pytest.mark.parametrize(("metre", "gap", "holds"), [
    (COMMON, CROTCHET, True),            # exactly the felt beat (a crotchet)
    (COMMON, F(3, 16), False),           # under it
    (COMPOUND, F(3, 8), True),           # 6/8 is felt in dotted crotchets
    (COMPOUND, CROTCHET, False),         # a crotchet is under 6/8's felt beat
])
def check_a_general_hold_is_a_felt_beat_with_no_attack(metre: tuple[int, int], gap: Fraction, holds: bool) -> None:
    assert len(_report(_gap(metre, gap), metre=metre).stretches) == (2 if holds else 1)


def check_motion_in_the_beat_value_holds_nowhere() -> None:
    """Crotchets in both voices: every gap is a felt beat, but the motion never stops (no gap is twice the beat's):
    one stretch, the whole piece."""
    surface = _surface(_run(F(0), F(8), CROTCHET, UPPER), _run(F(0), F(8), CROTCHET, LOWER), F(8))
    assert _seconds(_report(surface)) == [F(32)]


def _stop(head: Fraction, value: Fraction) -> dict:
    """Both voices run *value* notes (after a *head* note) to bar 3's downbeat, both hold a crotchet there, then run
    on in semiquavers."""
    def voice(pitches: tuple[int, ...]) -> list[tuple]:
        return ([(F(0), head, pitches[0])] + _run(head, F(2), value, pitches) + [(F(2), CROTCHET, pitches[0])]
                + _run(F(9, 4), F(4), SEMI, pitches))
    return _surface(voice(UPPER), voice(LOWER), F(4))


@pytest.mark.parametrize(("head", "value", "holds"), [
    (QUAVER, QUAVER, True),              # a crotchet after quavers: exactly twice the motion -- it stopped
    (QUAVER, F(3, 16), False),           # a crotchet after dotted quavers: under twice -- the motion slowed only
])
def check_a_hold_is_twice_the_motion_before_it(head: Fraction, value: Fraction, holds: bool) -> None:
    assert len(_report(_stop(head, value)).stretches) == (2 if holds else 1)


def check_the_opening_gap_is_no_hold() -> None:
    """Both voices open on a minim before the motion starts: the stretch runs from the start."""
    upper = [(F(0), F(1, 2), 72)] + _run(F(1, 2), F(4), SEMI, UPPER)
    lower = [(F(0), F(1, 2), 48)] + _run(F(1, 2), F(4), CROTCHET, LOWER)
    assert _seconds(_report(_surface(upper, lower, F(4)))) == [F(16)]


# --- the articulated arrival: a clausula the surface articulates -----------------------------------------------------

def _clausula(landing: Fraction) -> dict:
    """The upper voice runs in quavers, D5 -> C5 on bar 3's downbeat; the lower walks in crotchets on C3, falls to G2
    on beat 4 of bar 2 and lands on C3 (5 -> 1) holding *landing*, then walks on. Eight bars."""
    upper = _run(F(0), F(15, 8), QUAVER, (72, 76)) + [(F(15, 8), QUAVER, 74)] + _run(F(2), F(8), QUAVER, (72, 76))
    lower = (_run(F(0), F(7, 4), CROTCHET, LOWER) + [(F(7, 4), CROTCHET, 43), (F(2), landing, 48)]
             + _run(F(2) + landing, F(8), CROTCHET, LOWER))
    return _surface(upper, lower, F(8))


def check_an_arrival_where_the_bass_lands_long_interrupts() -> None:
    """The bass lands on a minim (twice its crotchets, a felt beat or more) while the figure runs on: the motion
    THINS -- an interruption of one felt beat at the arrival."""
    assert _seconds(_report(_clausula(F(1, 2)))) == [F(8), F(23)]


def check_an_arrival_the_surface_does_not_articulate_does_not_interrupt() -> None:
    assert len(_report(_clausula(CROTCHET)).stretches) == 1


def check_a_one_voice_surface_has_no_arrival_and_still_reports() -> None:
    surface = {0: tuple(_run(F(0), F(4), SEMI, UPPER) + [(F(4), F(1, 2), 72)])}
    assert _seconds(_report(surface)) == [F(16)]


# --- the line, the surface, the refusals ------------------------------------------------------------------------------

def check_the_line_names_its_mode_and_no_genre() -> None:
    line = breath_report_line(_report(_clausula(F(1, 2))))
    assert BREATH_REPORT_MODE == "report" and line.startswith("Breath report (report, never gating): q=60; 2 stretches")
    assert "one arc" not in line


def check_surface_of_reads_each_voice_in_onset_then_pitch_order() -> None:
    notes = [Note(pitch=60, onset=F(1, 4), duration=QUAVER, voice=1, degree=1),
             Note(pitch=72, onset=F(0), duration=CROTCHET, voice=0, degree=1),
             Note(pitch=55, onset=F(0), duration=CROTCHET, voice=1, degree=5),
             Note(pitch=52, onset=F(0), duration=CROTCHET, voice=1, degree=3)]
    assert surface_of(notes) == {0: ((F(0), CROTCHET, 72),),
                                 1: ((F(0), CROTCHET, 52), (F(0), CROTCHET, 55), (F(1, 4), QUAVER, 60))}


@pytest.mark.parametrize(("surface", "message"), [
    ({}, "every voice of the surface needs notes"),
    ({0: ()}, "every voice of the surface needs notes"),
    ({0: ((0.0, QUAVER, 60),)}, "exact Fraction onsets"),
    ({0: ((F(0), F(0), 60),)}, "positive Fraction"),
])
def check_a_surface_without_exact_notes_is_refused(surface: dict, message: str) -> None:
    with pytest.raises(AssertionError, match=message):
        _report(surface)


@pytest.mark.parametrize("planned", [
    [(2, F(2), F(2))],                   # lands at its barline
    [(2, F(7, 4), F(9))],                # its barline past the last attack (4)
    [(0, F(-1, 4), F(0))],               # before the piece
])
def check_a_planned_breath_off_the_piece_is_refused(planned: list) -> None:
    with pytest.raises(AssertionError, match="pass the plan's own breaths"):
        _report(_rest_in(0, QUAVER), planned=planned)


def check_a_runner_that_is_no_voice_of_the_surface_is_refused() -> None:
    with pytest.raises(AssertionError, match="are not all voices of the surface"):
        _report(_rest_in(0, QUAVER), runner_by_bar={1: 2})


def check_a_tempo_of_zero_is_refused() -> None:
    with pytest.raises(AssertionError, match="positive whole quarter bpm"):
        _report(_rest_in(0, QUAVER), tempo_bpm=0)
