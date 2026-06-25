"""#0098: the subject/answer span is fit to the SCORED consort compass at
generation, not only at placement.

A consort voice rides a narrow monophonic instrument (a recorder spans 23
semitones). The subject generator's span constants are calibrated for the
keyboard's wide union (SUBJECT_MAX_SPAN_DIATONIC = 14 diatonic steps, which
realises as wide as 24 semitones), so a wide subject pokes one or more notes
past the recorder's compass at EVERY integer octave -- a range the forces
cannot play (R014). The realiser places each voice on the 12-semitone octave
grid, so a line merely no-wider-than the compass is not enough: unless the
width leaves an octave's worth of slack it can leave one boundary note a
semitone outside the compass at every integer octave, in some key. The fix
binds the subject's span budget to the tightest scored voice's compass MINUS
that octave-grid slack, through the instrument data (A006): the generator
never emits a subject the narrowest voice cannot seat on the grid.

FALSIFIABILITY (CLAUDE.md: a validator that never fails proves nothing):
``check_old_cap_admits_an_unseatable_span`` exhibits the exact input the fix
must reject -- a line at the OLD SUBJECT_MAX_SPAN_DIATONIC -- and uses the
precise per-line seat predicate ``line_seats_in_compass`` to show it does NOT
seat in the real recorder compass at any octave. If a regression loosened the
budget back to the keyboard constant, ``check_consort_subject_seats_in_voice``
(the end-to-end prevention check) would fire; this fixture proves the
prevention has teeth by exhibiting the span it must forbid.
"""
from __future__ import annotations

import pytest

from common.domain import (
    GeneratedSubjectPair,
    InstrumentProfile,
    IntervalVocabulary,
    ResolvedBrief,
)
from forces.playability import tightest_voice_compass
from subject_generator.generate import generate
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    _max_semitone_width,
    line_seats_in_compass,
    max_diatonic_span_for_semitones,
)
from subject_generator.sg_constants import SUBJECT_MAX_SPAN_DIATONIC

# The real sinfonia consort (briefs/sinfonia_probe.yaml forces): an alto /
# tenor / bass recorder, each spanning 23 semitones.
_CONSORT_FORCES: tuple[str, ...] = (
    "recorder_alto", "recorder_tenor", "recorder_bass",
)
_RECORDER_COMPASS_SEMITONES: int = 23
# Absolute recorder compasses (concert MIDI), tightest-width voice the subject
# must seat in. Alto opens the exposition; every recorder is 23 semitones wide.
_ALTO_COMPASS: tuple[int, int] = (65, 88)
_TENOR_COMPASS: tuple[int, int] = (60, 83)
_BASS_COMPASS: tuple[int, int] = (53, 76)
# The recorder budget: max_semitone_width must leave an octave's slack (#0098).
_RECORDER_BUDGET: int = 7

# A two-octave line (C up to C = 14 diatonic steps) -- exactly the old hard
# span cap. Strictly diatonic ascent.
_TWO_OCTAVE_DEGREES: list[int] = [1, 2, 3, 4, 5, 6, 7, 1, 2, 3, 4, 5, 6, 7, 1]
_TWO_OCTAVE_PITCH_LEVELS: list[int] = list(range(15))  # 0..14 == 14-step span


def _consort_brief(seed: int) -> ResolvedBrief:
    """A three-voice consort brief (the sinfonia forces) for end-to-end
    generation. Mirrors the sinfonia_probe brief's shape."""
    return ResolvedBrief(
        genre="sinfonia",
        affect="Freude",
        mode="major",
        home_key="C",
        subject_key_path=["C"],
        answer_key_path=None,
        archetype="scalar",
        metre=(4, 4),
        voice_count=3,
        subject_length_bars=3,
        inversion_distances=[7, 7],
        stretto="expected",
        opening_degree=1,
        harmonic_rhythm="bar",
        scope="medium",
        opening_octave=4,
        codetta="optional",
        subject_modulates=False,
        answer_interval=8,
        exordium="three_part_exposition",
        instrument_profile=InstrumentProfile(
            name="recorder_alto",
            max_leap=12,
            requires_rest=True,
            breath_unit=None,
        ),
        seed=seed,
        sequenceability_weight=0.5,
        rhythmic_archetype="running",
        notes_per_bar=(3, 5),
        contour="mixed",
        interval_vocabulary=IntervalVocabulary(
            step_bias=0.0,
            max_leap_semitones=12,
            ascending_bias=0.5,
            chromaticism="none",
            min_characteristic_leap_semitones=4,
        ),
        forces=_CONSORT_FORCES,
    )


class CheckCompassBudget:
    """The diatonic-span budget derived from a semitone compass is the
    largest span guaranteed to octave-SEAT inside it (octave-grid slack)."""

    def check_recorder_compass_is_23_semitones(self) -> None:
        assert tightest_voice_compass(forces=_CONSORT_FORCES) == (
            _RECORDER_COMPASS_SEMITONES
        ), "the recorder consort's tightest voice spans 23 semitones"

    def check_budget_for_recorder_leaves_octave_slack(self) -> None:
        budget: int = max_diatonic_span_for_semitones(
            compass_semitones=_RECORDER_COMPASS_SEMITONES,
        )
        assert budget == _RECORDER_BUDGET, (
            f"a 23-semitone compass leaves an octave of grid slack only up to "
            f"a {_RECORDER_BUDGET}-diatonic-step line, got budget {budget}"
        )
        # The guarantee: the budget's worst-case width seats with octave slack
        # in BOTH modes; the next step over breaks it.
        for scale in (MAJOR_SCALE_ST, MINOR_SCALE_ST):
            assert _max_semitone_width(scale=scale, diatonic_span=budget) <= (
                _RECORDER_COMPASS_SEMITONES - 11
            )
        assert any(
            _max_semitone_width(scale=scale, diatonic_span=budget + 1)
            > _RECORDER_COMPASS_SEMITONES - 11
            for scale in (MAJOR_SCALE_ST, MINOR_SCALE_ST)
        ), "budget+1 must breach the octave-grid slack, else it is not maximal"

    def check_budget_is_monotone_in_compass(self) -> None:
        # A wider compass never yields a smaller budget.
        prev: int = -1
        for compass in range(0, 48):
            budget: int = max_diatonic_span_for_semitones(compass_semitones=compass)
            assert budget >= prev, (
                f"budget fell as compass grew: {compass} -> {budget} < {prev}"
            )
            prev = budget


class CheckSeatPredicate:
    """``line_seats_in_compass`` answers, exactly, whether a realised line can
    be octave-seated inside a compass."""

    def check_narrow_line_seats(self) -> None:
        # A one-octave line (8 diatonic steps == 12 semitones) seats in any
        # 23-semitone recorder compass.
        degrees: list[int] = [1, 2, 3, 4, 5, 6, 7, 1]
        pls: list[int] = [0, 1, 2, 3, 4, 5, 6, 7]
        for compass in (_ALTO_COMPASS, _TENOR_COMPASS, _BASS_COMPASS):
            assert line_seats_in_compass(
                degrees=degrees, pitch_levels=pls, home_key="C",
                opening_degree=1, compass=compass,
            ), f"a one-octave line must seat in the recorder compass {compass}"

    def check_two_octave_line_does_not_seat(self) -> None:
        # A two-octave line is wider than the 23-semitone compass, so no octave
        # seats it -- the seat predicate must say so.
        for compass in (_ALTO_COMPASS, _TENOR_COMPASS, _BASS_COMPASS):
            assert not line_seats_in_compass(
                degrees=_TWO_OCTAVE_DEGREES,
                pitch_levels=_TWO_OCTAVE_PITCH_LEVELS,
                home_key="C", opening_degree=1, compass=compass,
            ), f"a two-octave line must NOT seat in recorder compass {compass}"


class CheckFalsifiability:
    """The prevention must reject the pre-fix behaviour."""

    def check_old_cap_admits_an_unseatable_span(self) -> None:
        # The retired hard span cap was SUBJECT_MAX_SPAN_DIATONIC (14 diatonic
        # steps). Exhibit a line at that cap and show, with the precise seat
        # predicate, that it does NOT seat in the real recorder compass at any
        # octave -- the defect the budget now forbids at generation.
        old_cap: int = SUBJECT_MAX_SPAN_DIATONIC
        budget: int = max_diatonic_span_for_semitones(
            compass_semitones=_RECORDER_COMPASS_SEMITONES,
        )
        assert old_cap > budget, (
            f"the old span cap {old_cap} must exceed the recorder budget "
            f"{budget} for this fixture to exhibit the defect; if they are "
            f"equal the cap no longer admits an unseatable span"
        )
        span: int = (
            max(_TWO_OCTAVE_PITCH_LEVELS) - min(_TWO_OCTAVE_PITCH_LEVELS)
        )
        assert span == old_cap, (
            f"the falsifiability line must span exactly the old cap {old_cap}, "
            f"got {span}"
        )
        assert not line_seats_in_compass(
            degrees=_TWO_OCTAVE_DEGREES,
            pitch_levels=_TWO_OCTAVE_PITCH_LEVELS,
            home_key="C", opening_degree=1, compass=_ALTO_COMPASS,
        ), (
            f"a {old_cap}-diatonic-step line must NOT seat in the recorder -- "
            f"this is the #0098 defect the budget now prevents at generation"
        )


class CheckConsortGenerationPrevention:
    """End-to-end: a consort subject is generated within the seating budget."""

    @pytest.mark.parametrize("seed", [7, 256, 42, 13])
    def check_consort_subject_seats_in_voice(self, seed: int) -> None:
        # The seeds the finding names: 7 and 256 produced a wider-than-recorder
        # subject before the fix; 42 and 13 already fit. Every one must now
        # generate a subject (and CS) within the seating budget, so its
        # realised line octave-seats inside every recorder voice at every key.
        budget: int = max_diatonic_span_for_semitones(
            compass_semitones=tightest_voice_compass(forces=_CONSORT_FORCES),
        )
        pair: GeneratedSubjectPair = generate(brief=_consort_brief(seed=seed))
        subject_span: int = (
            max(pair.subject_pitch_levels) - min(pair.subject_pitch_levels)
        )
        cs_span: int = max(pair.cs1_pitch_levels) - min(pair.cs1_pitch_levels)
        assert subject_span <= budget, (
            f"seed {seed}: subject span {subject_span} diatonic steps exceeds "
            f"the recorder seating budget {budget} -- it cannot be octave-"
            f"seated in the 23-semitone recorder in every key (#0098)"
        )
        assert cs_span <= budget, (
            f"seed {seed}: countersubject span {cs_span} exceeds the recorder "
            f"seating budget {budget}"
        )
        # And the realised home-key line actually seats in the alto compass.
        assert line_seats_in_compass(
            degrees=pair.subject_degrees,
            pitch_levels=pair.subject_pitch_levels,
            home_key=pair.home_key, opening_degree=pair.subject_degrees[0],
            compass=_ALTO_COMPASS,
        ), f"seed {seed}: generated subject does not seat in the alto compass"
