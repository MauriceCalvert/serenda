"""A1, plan-hard seat clearance (`planner.register_principal_clearance`; prelude_voices.md S10 S1.3, S4.5; #0264).

Wired at B1 into `register_script_costs_spans.figuration_bars` on every spun walk bar, composed after C29's apex hook; the
last section solves through it. The walk gives priority to the nominal candidates. An ordinary support can also
admit a physical support root if every nominal option fails. The runner roots are the runner's
PLANNED roots, read from the line-plan door fill 1 stamps (`support_seat.planned_runner_root`, its bar's octave shift
included; docs/Tier3_Design/figure_memory.md S3.4), and the A1 hook refuses a seat that does not clear its runner by
FIGURATION_SUPPORT_CLEARANCE on the bar's first window AND on each later window, where the seat judged is the one fill
2 derives from the node's (the `register_later_windows` arithmetic, `planned_support_seat_at` here as the oracle). B1
calls the module from `register_script_costs_spans.figuration_bars`, so it may import nothing from there. Every fixture
carries its runner door (`tests.runner_door_fixture`): at the trajectory seat, or stated outright where it plans a
shifted root. Must-rejects (E007): a seat inside the clearance at w0, a later window with no clearing seat, a crossing,
a pedal span's runner, a span with no door, runner roots that miss the bar, an empty composition, a hook returning a
bool, an import of the span builder, and a spun walk with no clearing candidate at the solve. The runner, its walk and
the side between them are the span's planned texture's (`span_frame.texture_of`; the parts core's K5): the hook judges
the walk on the texture's STAMPED side.
"""
import ast
from dataclasses import replace
from fractions import Fraction

import pytest

import planner.register_principal_clearance as clearance_module
from common.constants import FIGURATION_SUPPORT_CLEARANCE
from common.domain import FigurationSpec, GestureCell, HarmonicGrid, Instrument, Scoring
from common.domain_register import ApexSpan, GatherSpec, HomeBand, RegisterFrame
from common.domain_lane import WindowLane
from common.testing.dto_builders import a_figuration_spec, a_instrument, a_scoring, a_slot, a_textured, a_variant
from common.domain_span_texture import SpanTexture
from planner.register_principal_clearance import Hook, compose_admissible, principal_runner_hook, runner_roots
from planner.register_script_solve import solve_register_script
from register.chord_window import bar_windows
from register.seat_window import cell_reach
from register.skeleton import key_pos_midi
from register.span_frame import texture_of
from register.support_seat import clearance_gap, figure_seat, planned_support_seat_at
from tests.runner_door_fixture import planned_at, with_runner_door

CELL = GestureCell(intervals=(1, 1), durations=(Fraction(1, 4),) * 3)   # reach (2, 0)
BL = Fraction(1)
MIDI = key_pos_midi("C")
TONIC = a_slot()
DOMINANT = a_slot(start=BL / 2, function="D", numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2}))
SPLIT = HarmonicGrid(slots=(replace(TONIC, end=BL / 2), DOMINANT))    # bar 1: C, then G at the half
WHOLE = HarmonicGrid(slots=(TONIC,))                                  # bar 1: C throughout


def _scoring(walk: Instrument | None = None) -> Scoring:
    """The harpsichord (RH 53-89 on v0, LH 29-65 on v1), the walk's hand optionally re-compassed."""
    base = a_scoring()
    return base if walk is None else replace(base, assignments={0: base.assignments[0], 1: walk})


def _bare(*, fig_target: int) -> FigurationSpec:
    """One soprano-led spun bar, the figure's trajectory at *fig_target*, no door: the texture is the two-part
    keyboard's, as the texture plan stamps it (the runner v0 above the walk v1)."""
    return a_textured(spec=replace(
        a_figuration_spec(start_bar=1, bars=1, gait_variant=a_variant(register_targets=(fig_target,))),
        spun_cell=CELL, figure_family="spun_gesture"), scoring=a_scoring())


def _spec(*, fig_target: int, lanes: dict[tuple[int, int], int] | None = None, grid: HarmonicGrid = WHOLE,
          scoring: Scoring | None = None) -> FigurationSpec:
    """`_bare`'s bar with its runner door (each window planned at its trajectory seat on *scoring*'s figure hand,
    shift 0) over *grid*'s windows; *lanes* stamps walk seats per (bar, w)."""
    (spec,) = with_runner_door(figurations=[_bare(fig_target=fig_target)], grid=grid, bar_length=BL,
                               scoring=scoring or _scoring())
    door = None if lanes is None else {1: {key: WindowLane(target=t, lo=0, hi=127, derived=key[1] > 0)
                                           for key, t in lanes.items()}}
    return replace(spec, gait_variant=replace(spec.gait_variant, lanes=door))


def _texture(spec: FigurationSpec) -> SpanTexture:
    texture = texture_of(spec=spec)
    assert (texture.runner, texture.principal, texture.runner_above) == (0, 1, True), "fixture: soprano-led"
    return texture


def _hook(spec: FigurationSpec, scoring: Scoring, grid: HarmonicGrid) -> tuple[Hook, dict[tuple[int, int], int]]:
    _texture(spec)
    runners = runner_roots(spec=spec, grid=grid, bar_length=BL)
    return principal_runner_hook(spec=spec, scoring=scoring, bar=1, grid=grid, bar_length=BL,
                                 runners=runners), runners


# ---- the import edge and the runner roots ---------------------------------------------------------------------

def check_the_module_imports_nothing_from_the_span_builder() -> None:
    """Must-reject in effect: B1's caller is `register_script_costs_spans.figuration_bars`, so an import from it here would
    close a cycle the moment B1 lands. The hook needs only the node's seat, never the span's candidates."""
    tree = ast.parse(open(clearance_module.__file__, encoding="utf-8").read())
    imported = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)} | {
        alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    assert "planner.register_script_costs" not in imported, imported
    assert not {name for name in imported if name and name.startswith("planner.")}, (
        f"the A1 module reaches into the planner ({sorted(imported)}): its B1 caller is a planner module")


@pytest.mark.parametrize("fig_target", [60, 72])
def check_a_runner_root_is_the_doors_planned_root_on_every_window(fig_target: int) -> None:
    """Both windows of a split bar: the runner root is the door's planned root on that window -- at shift 0 the
    trajectory seat (`figure_seat`) -- whatever the walk's lane there (the figure never yields)."""
    scoring = _scoring()
    spec = _spec(fig_target=fig_target, lanes={(1, 0): 48, (1, 1): 43}, grid=SPLIT)
    _texture(spec)
    runners = runner_roots(spec=spec, grid=SPLIT, bar_length=BL)
    up, down = cell_reach(CELL.intervals)
    windows = bar_windows(bar=1, bar_length=BL, grid=SPLIT)
    assert set(runners) == {(1, 0), (1, 1)}
    for w, window in enumerate(windows):
        assert runners[(1, w)] == MIDI(figure_seat(slot=window.slot, spec=spec, bar=1, frame_key="C", up=up,
                                                   down=down, fig_inst=scoring.assignments[0]))
    assert runners[(1, 0)] == fig_target, "the trajectory names the figure's octave exactly (L025)"
    shifted = planned_at(spec, windows={(1, 0): (Fraction(0), BL / 2, fig_target + 12, 1),
                                        (1, 1): (BL / 2, BL, runners[(1, 1)] + 12, 1)})
    assert runner_roots(spec=shifted, grid=SPLIT, bar_length=BL) == {
        key: root + 12 for key, root in runners.items()}, "the door's root, its bar's shift included"


def check_a_pedal_span_has_no_runner_to_clear() -> None:
    """Must-reject: a span with no spun cell seats no runner against its walk."""
    spec = replace(_spec(fig_target=72), spun_cell=None)
    with pytest.raises(AssertionError, match="has no spun cell"):
        runner_roots(spec=spec, grid=WHOLE, bar_length=BL)


# ---- the A1 hook -----------------------------------------------------------------------------------------------

def check_a_seat_inside_the_clearance_fails_its_first_window_row() -> None:
    """Must-reject: under a figure rooted on 60 the LH seat 60 has no gap at all (0 < 8) and fails the w0 row by
    name; 48 and 36 clear by 12 and 24."""
    hook, runners = _hook(_spec(fig_target=60), _scoring(), WHOLE)
    assert runners == {(1, 0): 60}
    assert hook({1: 60}) == ("principal_runner v1/v0 bar 1 w0",)
    assert hook({1: 48}) == () and hook({1: 36}) == ()


def check_a_crossing_fails_like_a_short_gap() -> None:
    """Must-reject: a walk hand reaching 77 seats C at 72, ABOVE the soprano-led figure's 60 -- a negative gap, a
    crossing, refused by the same row."""
    scoring = _scoring(a_instrument(name="lh", sounding_low=29, sounding_high=77))
    hook, runners = _hook(_spec(fig_target=60), scoring, WHOLE)
    assert clearance_gap(seat_midi=72, fig_root_midi=runners[(1, 0)], fig_is_upper=True) < 0, "fixture: a crossing"
    assert hook({1: 72}) == ("principal_runner v1/v0 bar 1 w0",)
    assert hook({1: 48}) == ()


def check_a_later_window_with_no_clearing_seat_fails_its_row_for_every_node() -> None:
    """Must-reject: a walk hand of 60-70 seats C at 60 (12 under the figure's 72, clear) but G at 67 alone, the
    figure's own G in the second window. Whatever the node's seat, the render's derived seat there cannot clear,
    so the w1 row fails -- and only it."""
    scoring = _scoring(a_instrument(name="lh", sounding_low=60, sounding_high=70))
    hook, runners = _hook(_spec(fig_target=72, grid=SPLIT, scoring=scoring), scoring, SPLIT)
    assert runners == {(1, 0): 72, (1, 1): 67}
    assert hook({1: 60}) == ("principal_runner v1/v0 bar 1 w1",)


def check_the_later_window_judges_the_seat_the_render_derives() -> None:
    """On the harpsichord, split C | G under a figure rooted on 60: every node's w1 verdict is the clearance of the
    seat `planned_support_seat_at` derives aimed at it -- the `register_later_windows` arithmetic -- and w0's its
    own."""
    scoring = _scoring()
    spec = _spec(fig_target=60, grid=SPLIT)
    hook, runners = _hook(spec, scoring, SPLIT)
    _texture(spec)
    for seat in (36, 48, 60):
        sup = planned_support_seat_at(slot=DOMINANT, spec=spec, bar=1, w=1, frame_key="C",
                                      sup_inst=scoring.assignments[1], sup_target=seat)
        expected = [w for w, placed in ((0, seat), (1, MIDI(sup))) if clearance_gap(
            seat_midi=placed, fig_root_midi=runners[(1, w)], fig_is_upper=True) < FIGURATION_SUPPORT_CLEARANCE]
        assert hook({1: seat}) == tuple(f"principal_runner v1/v0 bar 1 w{w}" for w in expected)
    assert hook({1: 60}) == ("principal_runner v1/v0 bar 1 w0",), "fixture: the figure's own octave fails w0 only"


def check_the_hook_judges_the_walk_on_the_textures_stamped_side() -> None:
    """K5 (nvoice_parts.md S4.5, S10.6 item 54): the side is the texture's, never re-derived from the part order. The
    same soprano-led bar stamped with its runner BELOW its walk -- the side K7's geometry may give a distinct pair --
    refuses the seat under the figure (now a crossing) and admits the one twelve above it; stamped above, the reverse.
    Falsifiable against a hook that read the part order: it judges both stamps alike."""
    scoring = _scoring(a_instrument(name="lh", sounding_low=29, sounding_high=77))
    spec = _spec(fig_target=60)
    below = replace(spec, texture=replace(spec.texture, runner_above=False))
    verdicts: dict[bool, tuple[tuple[str, ...], tuple[str, ...]]] = {}
    for stamped in (spec, below):
        runners = runner_roots(spec=stamped, grid=WHOLE, bar_length=BL)
        hook = principal_runner_hook(spec=stamped, scoring=scoring, bar=1, grid=WHOLE, bar_length=BL,
                                     runners=runners)
        verdicts[stamped.texture.runner_above] = (hook({1: 48}), hook({1: 72}))
    row = ("principal_runner v1/v0 bar 1 w0",)
    assert verdicts == {True: ((), row), False: (row, ())}


def check_runner_roots_that_miss_the_bar_are_refused() -> None:
    """Must-reject: roots that cover the first window of a split bar and not its second are another span's."""
    scoring = _scoring()
    spec = _spec(fig_target=72, grid=SPLIT)
    with pytest.raises(AssertionError, match="has 2 chord windows"):
        principal_runner_hook(spec=spec, scoring=scoring, bar=1, grid=SPLIT, bar_length=BL, runners={(1, 0): 72})


# ---- the composition -------------------------------------------------------------------------------------------

def check_a_composition_keeps_every_hooks_rows_in_order() -> None:
    """The apex rows first, then A1's -- on a node failing both, on one failing either, and on one failing none."""
    a1, _runners = _hook(_spec(fig_target=60), _scoring(), WHOLE)
    apex = compose_admissible(lambda seats: ("apex_supremacy v1 bar 1",) if seats[1] <= 48 else ())
    both = compose_admissible(apex, a1)
    assert both({1: 60}) == ("principal_runner v1/v0 bar 1 w0",)
    assert both({1: 48}) == ("apex_supremacy v1 bar 1",)
    assert compose_admissible(lambda seats: ("apex_supremacy v1 bar 1",), a1)({1: 60}) == (
        "apex_supremacy v1 bar 1", "principal_runner v1/v0 bar 1 w0")
    assert compose_admissible(a1, lambda seats: ("apex_supremacy v1 bar 1",))({1: 60})[0].startswith(
        "principal_runner"), "the order is the caller's"
    assert both({1: 36}) == ("apex_supremacy v1 bar 1",) and compose_admissible(a1)({1: 36}) == ()


def check_an_empty_composition_is_refused() -> None:
    with pytest.raises(AssertionError, match="name the hooks to compose"):
        compose_admissible()


def check_a_hook_returning_a_bool_is_refused() -> None:
    """Must-reject: a bool from a composed hook would admit every node it means to refuse."""
    with pytest.raises(AssertionError, match="each must return the tuple"):
        compose_admissible(lambda seats: True)({1: 60})


# ---- the wiring (B1): the walk's seat is chosen clear of its runner ------------------------------------------------

def _low_figure_scoring(walk_low: int) -> Scoring:
    """The figure's hand reaching down to 36, so it can root on 48 -- the walk's own nearest seat to its home (52);
    the walk's hand from *walk_low*, which decides whether its candidates hold 36."""
    base = a_scoring()
    return replace(base, assignments={0: a_instrument(name="rh", sounding_low=36, sounding_high=89),
                                      1: a_instrument(name="lh", sounding_low=walk_low, sounding_high=65)})


def _frame() -> RegisterFrame:
    """A frame whose apex binds nothing, so A1 is the only row that can refuse a walk seat."""
    return RegisterFrame(home={0: HomeBand(64.0, 3), 1: HomeBand(52.0, 3)}, shape={0: "flat", 1: "flat"},
                         opening={0: 0, 1: 0}, apex=ApexSpan(1, 1, {0: 127, 1: 127}),
                         gather=GatherSpec(1, {0: 60, 1: 48}), home_shift=None)


def _walk_seat(spec: FigurationSpec, scoring: Scoring) -> int:
    script = solve_register_script(frame=_frame(), events=(), figurations=[a_textured(spec=spec, scoring=scoring)],
                                   entries=[], episodes=[], grid=WHOLE, scoring=scoring, total_bars=1, bar_length=BL)
    return script.bars[1][0].target


def check_the_solve_seats_a_spun_walk_clear_of_its_runner() -> None:
    """Under a figure rooted on 48, the walk's nearest seat to its home is 48 itself -- where the pedal twin (no
    runner, the apex row alone) seats it. The spun walk refuses 48 (gap 0) and 60 (a crossing) where it is chosen
    and takes 36, twelve below: the render no longer has to re-octave it (census (i)'s `reoctave`)."""
    scoring = _low_figure_scoring(walk_low=24)
    spec = _spec(fig_target=48, scoring=scoring)
    assert runner_roots(spec=spec, grid=WHOLE, bar_length=BL) == {(1, 0): 48}, "fixture: the figure roots on 48"
    assert _walk_seat(replace(spec, spun_cell=None, figure_family=a_figuration_spec().figure_family, texture=None),
                      scoring) == 48, "fixture: unhooked, the walk sits in the figure's own octave"
    assert _walk_seat(spec, scoring) == 36


def check_an_ordinary_support_can_take_a_physical_root_near_its_compass_floor() -> None:
    """The support's C2 (36) fits its 32-65 compass and clears the runner's C3 (48)."""
    scoring = _low_figure_scoring(walk_low=32)
    spec = _spec(fig_target=48, scoring=scoring)
    assert runner_roots(spec=spec, grid=WHOLE, bar_length=BL) == {(1, 0): 48}
    assert _walk_seat(spec, scoring) == 36


def check_a1_reads_the_planned_root_shift_included() -> None:
    """The runner roots are the door's (figure_memory.md S3.4, A.0 R1/R14): a figure planned at 48 and shifted +1
    roots on 60, so the walk keeps its own 48, twelve below -- where the trajectory root (48) sends it to 36
    (`check_the_solve_seats_a_spun_walk_clear_of_its_runner`)."""
    scoring = _low_figure_scoring(walk_low=24)
    spec = planned_at(_bare(fig_target=48), windows={(1, 0): (Fraction(0), BL, 60, 1)})
    assert runner_roots(spec=spec, grid=WHOLE, bar_length=BL) == {(1, 0): 60}
    assert _walk_seat(spec, scoring) == 48


def check_a1_refuses_a_span_with_no_door() -> None:
    """Must-reject (L031): a span the runner plan never stamped has no planned root -- a planner-order defect."""
    with pytest.raises(AssertionError, match=r"carries no line-plan door"):
        runner_roots(spec=_bare(fig_target=48), grid=WHOLE, bar_length=BL)


def check_a_spun_walk_with_no_clearing_candidate_is_refused_by_name() -> None:
    """Must-reject (L030): a walk hand from 40 holds C at 48 and 60 only -- 48 is the figure's own root, 60 crosses
    it -- so the solve names the row and seats nothing, never a seat the render would have to relax."""
    scoring = _low_figure_scoring(walk_low=40)
    with pytest.raises(AssertionError, match=r"L030.*principal_runner v1/v0 bar 1 w0"):
        _walk_seat(_spec(fig_target=48, scoring=scoring), scoring)
