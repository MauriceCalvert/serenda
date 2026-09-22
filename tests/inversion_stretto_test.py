"""Tests for the subject-vs-inversion stretto offsets and the inversion demo
voice folded into the subject writer (andante/motifs/writers.py port).

``viable_inversion_stretto_offsets`` must return exactly the bounded candidate
delays at which the subject strettos viably against its own melodic inversion --
verified against an independent reimplementation over ``evaluate_stretto_offset``
-- and every returned offset must be viable and inside the half-span tightness
bound. ``_emit_inversion`` must realise the true mirror voice.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import GeneratedSubjectPair, SubjectZones
from counterpoint.stretto_tail import StatedLine, lead_line
from subject_generator.subject_dcp_stretto import evaluate_stretto_offset
from subject_generator.subject_dcp_stretto_offsets import viable_inversion_stretto_offsets
from midi.subject_writer_events import _emit_inversion
from theory.harmony import melodic_inversion

_METRE: tuple[int, int] = (4, 4)
_KEY: str = "C"


def _subject() -> tuple[list[int], list[int], list[Fraction]]:
    """A plain 8-note diatonic subject (one bar of quavers, arch then descent),
    with its own contour: stepwise, so the level is the degree delta."""
    degrees: list[int] = [1, 2, 3, 4, 5, 4, 3, 2]
    levels: list[int] = [d - degrees[0] for d in degrees]
    durations: list[Fraction] = [Fraction(1, 8)] * 8
    return degrees, levels, durations


def _companion() -> StatedLine:
    """A coextensive cs1 for the subject above (its own contour from 0): the leader carries
    its tail over the follower's overhang, so the certifier judges it (2026-09-22)."""
    degrees: list[int] = [3, 4, 5, 3, 2, 3, 1, 7]
    return StatedLine(
        degrees=tuple(degrees), durations=(Fraction(1, 8),) * 8,
        pitch_levels=(0, 1, 2, 0, -1, 0, -2, -3), alteration=None)


def _inversion(degrees: list[int], levels: list[int]) -> tuple[list[int], list[int]]:
    return melodic_inversion(
        degrees=degrees, pitch_levels=levels, opening_degree=degrees[0],
    )


def _candidate_onsets(durations: list[Fraction]) -> list[Fraction]:
    """Independent reimplementation of the delay candidates: every note onset
    after the first, dropping the final onset (== total span, no overlap)."""
    onsets: list[Fraction] = []
    t: Fraction = Fraction(0)
    for d in durations:
        t += d
        onsets.append(t)
    return onsets[:-1]


def check_matches_independent_evaluation_over_bounded_onsets() -> None:
    """The function equals: evaluate the inversion follower at every candidate
    onset inside the half-span bound, keep the viable ones. Independent oracle, so
    this is a real check of what the function computes, not a tautology."""
    degrees, levels, durations = _subject()
    inv_deg, inv_pl = _inversion(degrees, levels)
    max_offset: Fraction = sum(durations, Fraction(0)) / 2
    expected: list[Fraction] = []
    for offset in _candidate_onsets(durations):
        if offset > max_offset:
            break
        lead: StatedLine = lead_line(
            subject=StatedLine(degrees=tuple(degrees), durations=tuple(durations),
                               pitch_levels=tuple(levels), alteration=None),
            companion=_companion(), delay=offset)
        r = evaluate_stretto_offset(
            leader_degrees=list(lead.degrees), leader_pitch_levels=list(lead.pitch_levels),
            leader_durations=list(lead.durations),
            follower_degrees=inv_deg, follower_pitch_levels=inv_pl,
            follower_durations=durations,
            offset=offset, metre=_METRE, key=_KEY,
            leader_statement_span=sum(durations, Fraction(0)),
        )
        if r.viable:
            expected.append(offset)
    got: list[Fraction] = [
        r.offset for r in viable_inversion_stretto_offsets(
            subject_degrees=degrees, subject_pitch_levels=levels,
            subject_durations=durations,
            inversion_degrees=inv_deg, inversion_pitch_levels=inv_pl,
            metre=_METRE, key=_KEY, companion=_companion(),
        )
    ]
    assert got == expected, (got, expected)


def check_every_returned_offset_is_viable_and_bounded() -> None:
    """Invariants: only viable offsets, each strictly inside (0, span/2]."""
    degrees, levels, durations = _subject()
    inv_deg, inv_pl = _inversion(degrees, levels)
    max_offset: Fraction = sum(durations, Fraction(0)) / 2
    results = viable_inversion_stretto_offsets(
        subject_degrees=degrees, subject_pitch_levels=levels, subject_durations=durations,
        inversion_degrees=inv_deg, inversion_pitch_levels=inv_pl, metre=_METRE, key=_KEY,
        companion=_companion(),
    )
    for r in results:
        assert r.viable, r
        assert Fraction(0) < r.offset <= max_offset, r


def check_is_deterministic() -> None:
    degrees, levels, durations = _subject()
    inv_deg, inv_pl = _inversion(degrees, levels)
    runs = [
        [r.offset for r in viable_inversion_stretto_offsets(
            subject_degrees=degrees, subject_pitch_levels=levels,
            subject_durations=durations,
            inversion_degrees=inv_deg, inversion_pitch_levels=inv_pl,
            metre=_METRE, key=_KEY, companion=_companion(),
        )]
        for _ in range(3)
    ]
    assert runs[0] == runs[1] == runs[2], runs


def _toy_pair() -> GeneratedSubjectPair:
    """A minimal 2-voice pair carrying only what _emit_inversion reads (subject
    degrees / durations / pitch levels / home key); the rest is filled to satisfy
    the frozen dataclass."""
    return GeneratedSubjectPair(
        subject_degrees=[1, 3, 5],
        subject_durations=[Fraction(1, 4)] * 3,
        answer_degrees=[5, 7, 2],
        answer_durations=[Fraction(1, 4)] * 3,
        answer_type="tonal",
        cs1_degrees=[1, 1, 1],
        cs1_durations=[Fraction(1, 4)] * 3,
        cs2_degrees=None,
        cs2_durations=None,
        subject_pitch_levels=[0, 2, 4],
        cs1_pitch_levels=[0, 0, 0],
        cs2_pitch_levels=None,
        zones=SubjectZones(
            kopfmotiv_end=3, fortspinnung_end=3, kadenz_end=3, codetta_end=None,
        ),
        home_key="C",
        metre=_METRE,
    )


def check_emit_inversion_realises_the_mirror_voice() -> None:
    """The inversion span plays the subject upside down: [1,3,5] on C4
    ([60,64,67]) becomes [60,57,53]. Ties melodic_inversion -> _add_voice ->
    degrees_to_midi_with_octave end to end. All notes on the lead channel."""
    events: list = []
    end: Fraction = _emit_inversion(
        events=events, pair=_toy_pair(), key="C",
        subj_deg=1, subj_oct=4, pos=Fraction(0), gap=Fraction(1),
    )
    assert [e.pitch for e in events] == [60, 57, 53], [e.pitch for e in events]
    assert all(e.channel == 0 for e in events), events
    # Three quavers span 3/4; the returned onset is that plus the one-bar gap.
    assert end == Fraction(3, 4) + Fraction(1), end


def check_emit_inversion_differs_from_the_subject() -> None:
    """Falsifier: for an asymmetric subject the inverted voice is NOT the subject
    -- so the span is a genuine mirror, not a copy."""
    events: list = []
    _emit_inversion(
        events=events, pair=_toy_pair(), key="C",
        subj_deg=1, subj_oct=4, pos=Fraction(0), gap=Fraction(1),
    )
    assert [e.pitch for e in events] != [60, 64, 67], events
