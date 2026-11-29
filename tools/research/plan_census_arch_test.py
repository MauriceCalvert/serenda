"""tools/research/plan_census_arch: census item (vi) -- prelude_arch's bass-led SPIN seats and its diminished SPIN bars.

No compose: the plan is hand-built (dto_builders) over the phase layout HEAD's own `_phase_spans` gives a 13-bar
body in C (HEAD 1-4, SPIN 5-6 soprano-led, SPIN 7-8 bass-led, GATHER 9-11, PEDAL 12-13, final 14-15). Every seat
below is hand-computed from the default harpsichord scoring (RH 53-89 carries the bass-led walk, LH 29-65 the
figure), a cell of reach (1, 0), and each span's figure planned flat at its runner's seat target (the plan the
register trajectory stamps, and fill 1's door planning the runner there, `tests.runner_door_fixture` --
docs/Tier3_Design/figure_memory.md S3.4; the bass-led figure at the foundation's target, the walk's home the first
part's target lifted above it, 76 -- data/seat_targets/, K4):
  bar 7, F major: figure root F3 53; render seats 53/65/77/89, of which 65/77/89 clear 53 by 8, and the
    at-or-below-76 pick is 65 (legacy); the DP set at reach (2, 2) is 65/77, so the seat nearest 76 is 77 in
    both sets and the bar MOVES -- the roots straddle 76;
  bar 8, C major: figure root C3 48; render seats 60/72/84, the legacy pick 72, the DP set 72 alone -- no move.
Falsifiers (E007): a phase layout that disagrees with the plan and a split SPIN bar are each REFUSED, and the
summary refuses a row whose bass-led flag is not a bool. A stamped lane leaves the legacy column unchanged, proved
against the lane-reading seat, which differs on the same bars.
"""
from __future__ import annotations

import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plan_census_arch as arch  # noqa: E402
from nvoice_plan_read import DONE, PlanRead  # noqa: E402
from common.domain import FigurationSpec, GestureCell, HarmonicGrid  # noqa: E402
from common.domain_lane import WindowLane  # noqa: E402
from common.testing.dto_builders import (a_brief, a_cadence_spec, a_figuration_spec, a_grid, a_plan,  # noqa: E402
                                         a_scoring, a_seat_targets, a_slot, a_textured, a_variant)
from common.formation_load import load_formation  # noqa: E402
from composition_model import get_model  # noqa: E402
from composition_model.prelude_arch import _phase_spans, _phase_turns  # noqa: E402
from planner.owner_clock import OwnerParts  # noqa: E402
from register.skeleton import key_pos_midi  # noqa: E402
from register.span_frame import seat_target, texture_of  # noqa: E402
from register.support_seat import planned_support_seat  # noqa: E402
from tests.runner_door_fixture import with_runner_door  # noqa: E402

BODY_END, TOTAL = 13, 15
# The arch preset's owner parts on keyboard_2 (K2): the rotation from the first part, both pedals on it.
FORMATION = load_formation("keyboard_2")
PARTS = OwnerParts(rotation=(0, 1), pedal=0, develop=0, spin=0, migration=1)
CELL = GestureCell(intervals=(1, -1), durations=(Fraction(1, 8),) * 3)
C_MAJOR = (0, frozenset({0, 4, 7}))
CHORDS = {5: (11, frozenset({11, 2, 5})),       # vii-diminished triad (soprano-led SPIN bar)
          6: (11, frozenset({11, 2, 5, 9})),    # vii half-diminished seventh
          7: (5, frozenset({5, 9, 0})),         # IV major: the straddling bass-led bar
          8: C_MAJOR}                           # I major: the bass-led bar that does not move


def _grid(chords: dict[int, tuple[int, frozenset[int]]]) -> HarmonicGrid:
    return a_grid(slots=tuple(
        a_slot(start=Fraction(bar - 1), end=Fraction(bar), root_pc=chords.get(bar, C_MAJOR)[0],
               chord_pcs=chords.get(bar, C_MAJOR)[1]) for bar in range(1, TOTAL + 1)))


def _planned(fg: FigurationSpec) -> FigurationSpec:
    """*fg* with its texture planned on the fixture formation (`a_textured`: the runner its lead part, the principal
    and the side between them the formation's) and its figure register trajectory stamped flat at its runner's seat
    target, over the whole piece."""
    textured = a_textured(spec=fg, scoring=replace(a_scoring(), formation=FORMATION))
    target = seat_target(seats=a_seat_targets(), part=texture_of(spec=textured).runner, above_runner=False)
    return replace(textured, gait_variant=a_variant(register_targets=(target,) * TOTAL))


def _figurations(grid: HarmonicGrid | None = None) -> list[FigurationSpec]:
    """The phase layout's spans, planned, carrying fill 1's door over *grid* (the census grid by default)."""
    spans = [_planned(replace(fg, spun_cell=CELL) if label in ("HEAD", arch.SPIN) else fg)
             for label, fg in _phase_spans(home_key="C", body_end=BODY_END, key_journey=[(1, "C")],  # home throughout: the layout is key-independent
                                           turns=_phase_turns(body_end=BODY_END, parts=PARTS))]
    return with_runner_door(figurations=spans, grid=_grid(CHORDS) if grid is None else grid, bar_length=Fraction(1),
                            scoring=replace(a_scoring(), formation=FORMATION))


def _read(*, figurations: list[FigurationSpec] | None = None, grid: HarmonicGrid | None = None,
          model: str = "prelude_arch", stage: str = DONE, seed: int = 1000) -> PlanRead:
    plan = a_plan(genre="prelude_arch", total_bars=TOTAL, entries=[], cadences=[a_cadence_spec(bar=14, bars=2)],
                  harmonic_grid=_grid(CHORDS) if grid is None else grid,
                  figurations=_figurations(grid) if figurations is None else figurations)
    # The arch's own texture preset and the scoring's formation (K2): what the phase layout's owner parts are
    # resolved from, as `PreludeArchModel.build_spans` resolves them.
    return PlanRead(genre="prelude_arch", seed=seed, home_key=None, stage_reached=stage, refusal=None,
                    brief=replace(a_brief(genre="prelude_arch", home_key="C", seed=seed,
                                          composition_model="prelude_arch"), texture="arch_2v", schedule_type="preludes"),
                    scoring=replace(a_scoring(), formation=FORMATION), model=get_model(model), pair=None, plan=plan,
                    trace=())


def check_the_straddling_bar_moves_and_the_plain_one_does_not() -> None:
    (row,) = arch.measure(_read())
    assert row["spin_segments"] == [{"start": 5, "bars": 2, "lead_role": "soprano"},
                                    {"start": 7, "bars": 2, "lead_role": "bass"}]
    assert row["bars"] == [
        {"bar": 7, "degree": 4, "home": 76, "legacy_seat": 65, "nearest76_dp": 77, "nearest76_render": 77,
         "moves": True},
        {"bar": 8, "degree": 1, "home": 76, "legacy_seat": 72, "nearest76_dp": 72, "nearest76_render": 72,
         "moves": False}]
    assert (row["has_bass_led_spin"], row["octave_moves"], row["key"], row["metre"]) == (True, 1, "C", "4/4")


def check_diminished_spin_bars_are_counted_and_major_ones_are_not() -> None:
    (row,) = arch.measure(_read())
    assert row["vii_dim_bars"] == [{"bar": 5, "degree": 7, "quality": "diminished"},
                                   {"bar": 6, "degree": 7, "quality": "halfdim7"}]
    assert row["vii_dim_count"] == 2, "the major SPIN bars 7 and 8 are not counted"


def check_the_quality_decides_and_the_degree_is_only_reported() -> None:
    spec = a_figuration_spec(from_key="Am")
    natural = arch.dim_bar(spec=spec, bar=3, slot=a_slot(root_pc=7, chord_pcs=frozenset({7, 11, 2})))
    raised = arch.dim_bar(spec=spec, bar=4, slot=a_slot(root_pc=8, chord_pcs=frozenset({8, 11, 2})))
    assert natural is None, "a natural degree 7 in minor is a major chord, never vii-diminished"
    assert raised == {"bar": 4, "degree": 7, "quality": "diminished"}
    assert arch.DIMINISHED_QUALITIES == ("diminished", "halfdim7", "dim7")


def check_a_tie_goes_to_the_lower_seat() -> None:
    assert arch._nearest([70, 82], 76) == 70
    assert arch._nearest([82, 70], 76) == 70


def check_a_phase_layout_that_disagrees_with_the_plan_is_refused() -> None:
    flipped = [replace(fg, lead_part=FORMATION.first_in_order()) if fg.start_bar == 7 else fg
               for fg in _figurations()]
    with pytest.raises(AssertionError, match="is not the plan's figuration spans"):
        arch.measure(_read(figurations=flipped))
    with pytest.raises(AssertionError, match="is not the plan's figuration spans"):
        arch.measure(_read(figurations=[fg for fg in _figurations() if fg.start_bar != 9]))


def check_a_stamped_lane_leaves_the_legacy_column_unchanged() -> None:
    """The legacy column is aimed at the home explicitly, so a stamped lane never moves it. Falsifiable: the lane
    here seats the walk on each bar's top root -- 89 on bar 7's F, 84 on bar 8's C -- where the lane-reading
    `planned_support_seat` seats it (on its lane since S1.3); a legacy column that read the lane would report those
    instead of 65 and 72."""
    lanes = {0: {(bar, 0): WindowLane(target=84 if bar == 8 else 89, lo=0, hi=127, derived=False)
                 for bar in range(1, TOTAL + 1)}}
    stamped = [replace(fg, gait_variant=replace(fg.gait_variant, lanes=lanes)) if fg.start_bar == 7 else fg
               for fg in _figurations()]
    assert arch.measure(_read(figurations=stamped)) == arch.measure(_read())
    (spec,) = [fg for fg in stamped if fg.start_bar == 7]
    texture = texture_of(spec=spec)
    lane_read = [key_pos_midi("C")(planned_support_seat(
        slot=a_slot(root_pc=CHORDS[bar][0], chord_pcs=CHORDS[bar][1]), spec=spec, bar=bar, w=0,
        frame_key="C", sup_inst=a_scoring().assignments[texture.principal])) for bar in (7, 8)]
    assert lane_read == [89, 84], "the lane-reading seat differs, so the unchanged column is not vacuous"


def check_a_split_spin_bar_is_refused() -> None:
    halves = tuple(a_slot(start=Fraction(bar - 1, 1) + half, end=Fraction(bar - 1, 1) + half + Fraction(1, 2))
                   for bar in range(1, TOTAL + 1) for half in (Fraction(0), Fraction(1, 2)))
    with pytest.raises(AssertionError, match="2 chord windows"):
        arch.measure(_read(grid=a_grid(slots=halves)))


def check_only_prelude_arch_plans_give_rows_and_a_refusal_is_a_row() -> None:
    assert arch.measure(_read(model="device_schedule")) == []
    assert arch.measure(_read(stage="plan")) == [{"genre": "prelude_arch", "seed": 1000, "stage_reached": "plan"}]


def check_the_summary_reports_every_seed_and_the_band_value() -> None:
    moved = arch.measure(_read(seed=1000))[0]
    still = arch.measure(_read(seed=1001, grid=_grid({**CHORDS, 7: C_MAJOR})))[0]
    refused = arch.measure(_read(seed=1002, stage="register"))[0]
    summary = arch.summarise([moved, still, refused])
    assert summary["by_seed"] == {
        1000: {"has_bass_led_spin": True, "octave_moves": 1, "vii_dim_count": 2},
        1001: {"has_bass_led_spin": True, "octave_moves": 0, "vii_dim_count": 2}}
    assert (summary["min_octave_moves"], summary["seeds_without_move"], summary["refused_seeds"]) == (0, [1001], [1002])
    assert (summary["plans"], summary["seeds_with_bass_led_spin"], summary["vii_dim_by_degree"]) == (3, 2, {7: 4})
    assert arch.summarise([refused])["min_octave_moves"] is None


def check_the_summary_refuses_a_malformed_row() -> None:
    row = {**arch.measure(_read())[0], "has_bass_led_spin": "yes"}
    with pytest.raises(AssertionError, match="not a bool"):
        arch.summarise([row])


def check_the_module_exposes_one_item() -> None:
    (item,) = arch.ITEMS
    assert (item.artefact, item.measure, item.summarise) == ("arch_bass_seats.yaml", arch.measure, arch.summarise)
