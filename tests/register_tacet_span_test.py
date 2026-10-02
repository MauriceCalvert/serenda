"""The walk span builder reads the planned texture (prelude_voices.md S4.3 DPSpan, S4.5 "Script and presence"; S10 S1.4
B3): `register_script_costs_spans.figuration_bars` scripts the span's texture PRINCIPAL, read with its runner off the
texture (`span_frame.texture_of`, K3b, K5), and a span whose principal the texture seats T (a D.solo's) is production's
voiceless `tacet_nodes` -- exactly, no apex hook and no A1 hook -- so the script leaves that walk None and
`register_presence` holds it.

A sounding span's nodes are the texture principal's, one per bar with the hooks, and a T span beside it does not
touch them; a texture seating its principal off the lead part's is scripted on that principal. Must-reject (E007,
L021): a span with no planned texture is refused by name.
"""
from dataclasses import replace
from fractions import Fraction

import pytest

from common.constants_figuration import FIGURE_FAMILY_DIALOGUE
from common.constants_texture import OWNER_CAUSE_SPIN
from common.domain import FigurationSpec, GestureCell, HarmonicGrid, HarmonicSlot
from common.domain_register import RegisterFrame
from common.domain_span_texture import seated_texture
from common.testing.dto_builders import a_scoring, a_seat_targets, a_textured, a_variant
from planner.register_frame_draw import draw_frame
from planner.register_script_costs import DPSpan
from planner.register_script_costs_spans import build_dp_spans, tacet_nodes
from register.span_frame import seat_target
from tests.formed_scoring import formed
from tests.runner_door_fixture import with_runner_door

_BL = Fraction(1, 2)
_BARS = 4
_CELL = GestureCell(intervals=(2, 2, 2, -2), durations=(Fraction(1, 8),) * 5)
_DEG_PC_C = {1: 0, 4: 5, 5: 7}
_WALK, _FIG = 1, 0                                       # soprano-led on a_scoring: v0 runs the figure, v1 walks


def _grid() -> HarmonicGrid:
    prog = (1, 4, 5, 1)
    return HarmonicGrid(slots=tuple(
        HarmonicSlot(start=(b - 1) * _BL, end=b * _BL, local_key="C", function="T", numeral="I",
                     root_pc=_DEG_PC_C[prog[(b - 1) % 4]], chord_pcs=frozenset({0, 4, 7}),
                     raised_natural_pcs=frozenset(), is_dominant_prep=False)
        for b in range(1, _BARS + 1)))


def _frame() -> RegisterFrame:
    # Drawn by part (K7): `a_scoring` on its shipped formation, instruments untouched.
    return draw_frame(scoring=formed(a_scoring(), formation="keyboard_2"), slice_name="preludes", total_bars=_BARS,
                      seed=3)


def _spec(*, start_bar: int, runner: int = _FIG) -> FigurationSpec:
    """A two-bar spun span, its figure register trajectory stamped flat at *runner*'s seat target (fill 1 seats the
    runner off it, `figure_seat`, which refuses a span with none since K4)."""
    target = seat_target(seats=a_seat_targets(), part=runner, above_runner=False)
    return FigurationSpec(start_bar=start_bar, bars=2, from_key="C", progression=(1, 4),
                          spun_cell=_CELL, gait_variant=a_variant(register_targets=(target,) * _BARS))


def _spans(*, figurations: list[FigurationSpec]) -> tuple[DPSpan, ...]:
    """The walk spans, every textured span carrying fill 1's door (the builder reads the runner's planned roots off
    it, `runner_roots`; figure_memory.md S3.4); a span with no texture reaches the builder as it is."""
    textured = with_runner_door(figurations=[fg for fg in figurations if fg.texture is not None], grid=_grid(),
                                bar_length=_BL, scoring=a_scoring())
    door = textured[0].gait_variant.line_plan if textured else None
    stamped = [fg if fg.texture is None else replace(fg, gait_variant=replace(fg.gait_variant, line_plan=door))
               for fg in figurations]
    return build_dp_spans(frame=_frame(), figurations=stamped, entries=[], episodes=[], grid=_grid(),
                          scoring=a_scoring(), bar_length=_BL)


def _shape(*, span: DPSpan) -> tuple[object, ...]:
    """A node's placement data: everything the solver prices, less the hooks (closures compare by identity)."""
    return span.bars, span.voices, span.candidates, span.home_seat, span.window


def check_a_tacet_span_is_exactly_its_tacet_nodes() -> None:
    solo = a_textured(spec=_spec(start_bar=3), scoring=a_scoring(), tacet=True)
    assert _spans(figurations=[solo]) == tuple(tacet_nodes(fg=solo)), (
        "a T walk is production's voiceless node, no hook on it")


def check_a_sounding_span_scripts_its_principal_and_a_tacet_neighbour_leaves_it_alone() -> None:
    sounding = a_textured(spec=_spec(start_bar=1), scoring=a_scoring())
    solo = a_textured(spec=_spec(start_bar=3), scoring=a_scoring(), tacet=True)
    alone = _spans(figurations=[sounding])
    assert [span.bars for span in alone] == [(1,), (2,)]
    assert all(span.voices == (sounding.texture.principal,) == (_WALK,) and span.admissible is not None
               for span in alone), "one node per bar seating the texture's principal, the apex and A1 hooks on it"
    chained = _spans(figurations=[sounding, solo])
    assert [_shape(span=span) for span in chained[:2]] == [_shape(span=span) for span in alone]
    assert chained[2:] == tuple(tacet_nodes(fg=solo))


def check_a_span_with_no_planned_texture_is_refused() -> None:
    with pytest.raises(AssertionError, match=r"span at bar 1 carries no planned texture: .*planner.texture_plan"):
        _spans(figurations=[_spec(start_bar=1)])


def check_the_walk_scripted_is_the_textures_principal_not_the_lead_parts_walk() -> None:
    """L021, K3b (the harvested S2.14): the builder scripts the voice the planned TEXTURE seats principal, read off
    it (`span_frame.texture_of`), never the walk its lead part would give. A span that names no lead part -- whose
    figure would ride the top seat v0, walk v1 -- carrying a texture that seats v1 runner and v0 principal scripts
    v0, one node per bar. Falsifiable against a builder that read the lead part's seat: it scripts v1."""
    seats = a_seat_targets()
    swapped = seated_texture(runner=_WALK, principal=_FIG, runner_above=False, family=FIGURE_FAMILY_DIALOGUE,
                             cause=OWNER_CAUSE_SPIN, principal_tacet=False,
                             runner_target=seat_target(seats=seats, part=_WALK, above_runner=False),
                             principal_target=seat_target(seats=seats, part=_FIG, above_runner=True))
    spec = replace(_spec(start_bar=1, runner=_WALK), figure_family=FIGURE_FAMILY_DIALOGUE, texture=swapped)
    assert [(span.bars, span.voices) for span in _spans(figurations=[spec])] == [((1,), (_FIG,)), ((2,), (_FIG,))]
