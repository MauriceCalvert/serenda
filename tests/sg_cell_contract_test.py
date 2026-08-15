"""The subject-cell INVOCATION CONTRACT (`SubjectCellRequest`) and its two presets.

The contract exists because "what kind of cell to make" was inferred from the genre the
generator happened to be called for: both device_schedule genres draw from the kopfmotiv
search, but the invention wants a fugal HEAD and the prelude a tiled FIGURE. These tests
pin the two properties that differ and the two that must NOT.

Every gate here ships with the fixture it must REJECT (CLAUDE.md, falsifiability): a
statement that cannot tile the bar, and a request whose geometry admits nothing.
"""

import random
from fractions import Fraction

import pytest

from common.domain import GestureCell, IntervalVocabulary, ResolvedBrief
from subject_generator.kopfmotiv_filters import (
    _has_characteristic_leap,
    _passes_interest_filters,
)
from subject_generator.spun_cell import (
    SubjectCellRequest,
    figure_cell_request,
    generate_subject_cell,
    subject_cell_request,
)
from theory.metre import bar_length
from theory.sg_constants import KM_MIN_CHARACTERISTIC_LEAPS


def _brief(
    *,
    metre: tuple[int, int] = (4, 4),
    base_subdivision: int = 16,
    subject_length_bars: int = 1,
    cell_kind: str = "figure",
) -> ResolvedBrief:
    """A device_schedule prelude brief: the two contracts' real caller."""
    return ResolvedBrief(
        genre="prelude",
        affect="Zaertlichkeit",
        mode="major",
        home_key="C",
        subject_key_path=["C"],
        answer_key_path=None,
        archetype="scalar",
        metre=metre,
        voice_count=2,
        subject_length_bars=subject_length_bars,
        inversion_distances=[7],
        stretto="none",
        opening_degree=1,
        harmonic_rhythm="bar",
        scope="medium",
        opening_octave=4,
        codetta="none",
        subject_modulates=False,
        answer_interval=5,
        exordium="standard_exposition",
        seed=1000,
        sequenceability_weight=0.6,
        rhythmic_archetype="running",
        notes_per_bar=(3, 5),
        contour="mixed",
        interval_vocabulary=IntervalVocabulary(
            step_bias=0.75,
            max_leap_semitones=5,
            ascending_bias=0.5,
            chromaticism="chromatic_passing",
            min_characteristic_leap_semitones=3,
        ),
        composition_model="device_schedule",
        schedule_type="motion_preludes",
        cell_source="subject_generator",
        cell_kind=cell_kind,
        realizer="vm",
        idiom="dialogue",
        base_subdivision=base_subdivision,
    )


# ---------------------------------------------------------------------------
# The figure contract: the statement must TILE the bar
# ---------------------------------------------------------------------------


def check_figure_statement_divides_the_bar() -> None:
    """Every admitted note count yields a statement the composing bar divides evenly.

    This is the property `_fits_metre` enforces on the mined pool and the generator path
    never had: a statement that does not divide the bar is tiled with its last repeat
    truncated at the bar line (`realizer.spun_cell.spin_bar_figure`), so its accents
    contradict the metre in every bar."""
    brief: ResolvedBrief = _brief()
    request: SubjectCellRequest = figure_cell_request(brief)
    bl: Fraction = bar_length(metre=brief.metre)
    for n in request.note_counts:
        statement: Fraction = request.note_duration * n
        assert (bl / statement).denominator == 1, (
            f"{n} notes of {request.note_duration} span {statement}, which does not "
            f"divide a bar of {bl}")


def check_figure_contract_admits_only_four_notes_at_4_4() -> None:
    """At 4/4 in sixteenths the tiling rule leaves exactly one note count.

    3/16, 5/16 and 6/16 do not divide a whole-note bar; 4/16 does. The 3-note cells the
    zone rule also admitted -- seeds 1000/1002/1004 drew them -- are what this removes."""
    assert figure_cell_request(_brief()).note_counts == (4,)


def check_figure_contract_requires_no_leap() -> None:
    """A figure need not leap: BWV 863's mined motion-prelude figure spans no interval
    wider than a third, so a mandatory leap refuses a real Bach figure of this slice."""
    assert figure_cell_request(_brief()).min_characteristic_leaps == 0


def check_figure_contract_refuses_a_grain_the_bar_cannot_divide() -> None:
    """THE REJECTION FIXTURE. A grain whose every admissible statement fails to divide
    the bar must THROW naming the fix -- never silently admit an untileable statement.

    At 4/4 with a 1/6-note grain no count in 3..4 divides the bar (3/6 = 1/2 does, so
    push the grain finer: 1/10 gives 3/10 and 4/10, neither of which divides 1)."""
    with pytest.raises(AssertionError, match="divides a 4/4 bar"):
        figure_cell_request(_brief(base_subdivision=10))


def check_empty_request_is_refused() -> None:
    """THE REJECTION FIXTURE for the contract itself: a request admitting no note count
    is a broken geometry, and must be refused at construction rather than yielding an
    empty candidate pool three stages later."""
    with pytest.raises(AssertionError, match="at least one note count"):
        SubjectCellRequest(
            note_duration=Fraction(1, 16), note_counts=(),
            min_characteristic_leaps=0, span_limit=9)


# ---------------------------------------------------------------------------
# The subject contract: unchanged
# ---------------------------------------------------------------------------


def check_subject_contract_keeps_the_tunable_leap_requirement() -> None:
    """The fugal head contract is NOT relaxed -- the invention shares this generator and
    must be untouched by the prelude's figure contract."""
    assert subject_cell_request(
        _brief(cell_kind="subject")).min_characteristic_leaps == KM_MIN_CHARACTERISTIC_LEAPS


def check_subject_contract_keeps_the_zone_note_counts() -> None:
    """The subject contract's counts come from the kopfmotiv ZONE geometry, which at 4/4
    admits both 3 and 4 notes -- the very 3-note statement the figure contract rejects.
    The two contracts must therefore differ here, or the split bought nothing."""
    subject: SubjectCellRequest = subject_cell_request(_brief(cell_kind="subject"))
    figure: SubjectCellRequest = figure_cell_request(_brief())
    assert 3 in subject.note_counts
    assert 3 not in figure.note_counts


# ---------------------------------------------------------------------------
# The gate the contract parameterises
# ---------------------------------------------------------------------------


def check_stepwise_head_is_admitted_only_under_the_figure_contract() -> None:
    """A wholly stepwise head passes the interest gate at 0 required leaps and fails it
    at 1 -- the parameter is load-bearing, not decorative."""
    stepwise: tuple[int, ...] = (0, 1, 2, 3)   # pitch levels: all seconds
    assert _has_characteristic_leap(pitch_levels=stepwise, minimum=0)
    assert not _has_characteristic_leap(pitch_levels=stepwise, minimum=1)
    assert _passes_interest_filters(
        degrees=(1, 2, 3, 4), pitch_levels=stepwise, min_characteristic_leaps=0)
    assert not _passes_interest_filters(
        degrees=(1, 2, 3, 4), pitch_levels=stepwise, min_characteristic_leaps=1)


def check_generated_figure_cell_tiles_its_bar() -> None:
    """End to end: the cell the figure contract actually produces spans a whole division
    of the composing bar, so tiling states it whole."""
    brief: ResolvedBrief = _brief()
    cell: GestureCell = generate_subject_cell(
        brief=brief, rng=random.Random(brief.seed),
        request=figure_cell_request(brief))
    span: Fraction = sum(cell.durations, Fraction(0))
    assert (bar_length(metre=brief.metre) / span).denominator == 1, (
        f"generated cell {cell.intervals} spans {span}, which does not tile the bar")
