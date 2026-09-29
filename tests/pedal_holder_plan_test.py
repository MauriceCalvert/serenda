"""A pedal span's PLANNED holder per bar (prelude_voices.md S10 S1.0 C6): the texture planner draws it with
the render's own pick at the render's own Locus, and the render SOUNDS what the plan names.

On REAL plans of every spun-path Form (`common.testing.spun_plans`, chosen by `requires_texture`, never by genre
name -- M010), over the first seeds whose plans hold a pedal span on every Form and at least one DRONE bar
(the pedal is a drawn device and the drone a 7% class, so the seeds are searched for, never named): every
pedal span's `holder_by_bar` equals `draw_companion` at the Locus written out by hand from the SpanRecipe
`build_resolved_plan` gives the span -- the Locus the render drew at before C6 -- and it records that recipe's
phrase index and its own start bar. The chromatic probe's one-span plan draws at the index its plan gives, and
seats its parts at the seat targets it names, resolved on its scoring's formation (nvoice_parts.md S3.3, K4): a
scoring carrying no formation is refused, and the render seats the holder's pedal off the principal's target.

The render READS the plan: two plans of one span differing only in their holders sound different holders, and
the stall detector is handed exactly the bars whose planned holder walks. A pedal span leaves no companion close
(prelude_voices.md S10 S1.5a: the thread runs spun span to spun span only). Must-reject (E007): the render
refuses a pedal span with no texture, one whose holders were drawn at another phrase index, one moved to
another bar after its holders were drawn, and one handed a companion seed; a pedal texture with no holders, and a
spun one carrying some, are refused at construction.
"""
import dataclasses
from fractions import Fraction

import pytest

from common.constants import FIGURE_FAMILY_PEDAL
from common.domain import FigurationSpec, Note, Scoring
from common.domain_span_texture import SpanTexture
from common.seat_targets_load import load_seat_target_table
from common.testing.dto_builders import a_figuration_spec, a_grid, a_scoring, a_slot
from common.testing.scoring_builders import a_keyboard_scoring
from common.testing.spun_plans import SpunPlan, spun_path_forms, spun_plans
from realizer import realize_emit
from realizer.companion_state import EMPTY_COMPANION_STATE, NO_SEED, SEEDED, CompanionSeed
from realizer.realize_authored import authored_plan
from realizer.realize_companion_draw import HOLDER_DRONE, HOLDER_WALK, draw_companion
from realizer.realize_context import Locus
from realizer.realize_plan import ResolvedPlan, build_resolved_plan
from realizer.realize_span import realize_span
from realizer.seam_carry import empty_carry

# The seed search's bound: the floors below are met well inside it on every Form; a plan chain that stops
# drawing pedals or drones fails the floor loudly instead of passing on nothing.
_MAX_SEED: int = 40
_BARS: int = 4                    # the probe fixtures' span length
_BAR: Fraction = Fraction(1)      # a 4/4 bar in whole-note units
# The probe's scoring: the two-part keyboard, carrying the formation its seat targets resolve on (K4).
_SCORING: Scoring = a_keyboard_scoring()


def _drawn(*, phrase_index: int, spec: FigurationSpec, base_subdivision: int) -> tuple[str, ...]:
    """The holders the render drew before C6: `draw_companion` at segment 0, the span's own start bar."""
    locus = Locus(phrase_index=phrase_index, segment=0, span_start_bar=spec.start_bar,
                  base_subdivision=base_subdivision, is_minor=spec.from_key.endswith("m"))
    return tuple(draw_companion(locus=locus, ordinal=i) for i in range(spec.bars))


def _pedal_faults(p: SpunPlan) -> tuple[list[str], list[str]]:
    """(faults, the holder classes compared) over one real plan's pedal spans."""
    resolved = build_resolved_plan(figurations=tuple(p.plan.figurations), recipes={},
                                   base_subdivision=p.brief.base_subdivision)
    faults: list[str] = []
    compared: list[str] = []
    for spec in p.plan.figurations:
        where = f"{p.brief.genre} seed {p.brief.seed} span b{spec.start_bar}"
        texture = spec.texture
        if texture is None:
            faults.append(f"{where}: no texture")
            continue
        if spec.figure_family != FIGURE_FAMILY_PEDAL:
            if texture.holder_by_bar:
                faults.append(f"{where}: a {spec.figure_family} span carries holders")
            continue
        recipe = resolved.span_recipes[spec.start_bar]
        if (texture.phrase_index, texture.drawn_at_bar) != (recipe.phrase_index, spec.start_bar):
            faults.append(f"{where}: drawn at {(texture.phrase_index, texture.drawn_at_bar)}")
        if texture.holder_by_bar != _drawn(phrase_index=recipe.phrase_index, spec=spec,
                                           base_subdivision=recipe.base_subdivision):
            faults.append(f"{where}: holders {texture.holder_by_bar} are not the render's draw")
        compared.extend(texture.holder_by_bar)
    return faults, compared


def check_every_pedal_span_of_a_real_plan_carries_the_renders_own_holders() -> None:
    forms_with_pedal: set[str] = set()
    compared: list[str] = []
    for seed in range(1, _MAX_SEED + 1):
        for p in spun_plans(seeds=(seed,)):
            faults, classes = _pedal_faults(p)
            assert faults == [], faults
            compared.extend(classes)
            if classes:
                forms_with_pedal.add(p.brief.composition_model)
        if forms_with_pedal == set(spun_path_forms()) and HOLDER_DRONE in compared:
            return
    assert False, (f"seeds 1-{_MAX_SEED}: pedal spans on {sorted(forms_with_pedal)} of {spun_path_forms()}, "
                   f"{compared.count(HOLDER_DRONE)} drone bars of {len(compared)} -- the floors were not met")


def check_the_probe_draws_each_region_at_its_one_span_plans_index() -> None:
    """Two regions of one probe: each is its own one-span plan, so each draws at that plan's index (0) and its
    own start bar -- never at its position among the regions."""
    for spec in (a_figuration_spec(start_bar=1, bars=3), a_figuration_spec(start_bar=4, bars=5, from_key="Am")):
        claimed, resolved = authored_plan(spec=spec, scoring=_SCORING)
        recipe = resolved.span_recipes[spec.start_bar]
        texture = claimed.texture
        assert texture is not None and (texture.phrase_index, texture.drawn_at_bar) == (0, spec.start_bar), texture
        assert texture.holder_by_bar == _drawn(phrase_index=0, spec=spec, base_subdivision=recipe.base_subdivision)
        assert texture.principal_family == FIGURE_FAMILY_PEDAL


def check_the_probe_seats_its_parts_at_the_seat_targets_it_names() -> None:
    """The probe's runner (the first part) at the first part's seat target, its holder (the foundation) at the
    foundation's, unlifted below the runner -- the shipped file's values, read off the file (never restated)."""
    table = load_seat_target_table(name="ear_approved_2v")
    claimed, _resolved = authored_plan(spec=a_figuration_spec(start_bar=1, bars=_BARS), scoring=_SCORING)
    assert claimed.texture is not None and (claimed.texture.runner, claimed.texture.principal) == (0, 1)
    assert (claimed.texture.runner_target, claimed.texture.principal_target) == (
        dict(table.targets)["first_in_order"], dict(table.targets)["foundation"])


def check_the_probe_refuses_a_scoring_with_no_formation() -> None:
    """Must-reject (K4): the probe's seat targets resolve on the scoring's formation, so a hand-built scoring
    carrying none is refused by name, never seated off a guessed one."""
    with pytest.raises(AssertionError, match="resolve on the piece's formation, but this scoring carries none"):
        authored_plan(spec=a_figuration_spec(start_bar=1, bars=_BARS), scoring=a_scoring())


# ---- the render reads the plan -------------------------------------------------------------------------------

def _probe(holders: tuple[str, ...]) -> tuple[FigurationSpec, ResolvedPlan]:
    """The probe's one-span plan over bars 1-4 with its holders replaced by *holders*."""
    spec, resolved = authored_plan(spec=a_figuration_spec(start_bar=1, bars=_BARS), scoring=_SCORING)
    assert spec.texture is not None
    return dataclasses.replace(spec, texture=dataclasses.replace(spec.texture, holder_by_bar=holders)), resolved


def _render(spec: FigurationSpec, resolved: ResolvedPlan, seed: CompanionSeed = NO_SEED) -> list[Note]:
    notes, state = realize_span(
        spec=spec, resolved=resolved, scoring=_SCORING, bar_length=_BAR, metre=(4, 4),
        harmonic_grid=a_grid(slots=(a_slot(end=_BARS * _BAR),)), carry=empty_carry(voice_count=2), seed=seed)
    assert state == EMPTY_COMPANION_STATE, "a pedal span leaves no companion close (S1.5a: spun to spun only)"
    return notes


def check_the_render_sounds_the_planned_holder_not_its_own_draw() -> None:
    """All-drone and all-walk plans of one span: were the render drawing for itself, both would sound the same
    holder. The drone plan's holder re-strikes one pitch."""
    droned, resolved = _probe((HOLDER_DRONE,) * _BARS)
    walked, _ = _probe((HOLDER_WALK,) * _BARS)
    assert droned.texture is not None
    holder = droned.texture.principal
    drone_line = [(n.onset, n.duration, n.pitch) for n in _render(droned, resolved) if n.voice == holder]
    walk_line = [(n.onset, n.duration, n.pitch) for n in _render(walked, resolved) if n.voice == holder]
    assert drone_line != walk_line, drone_line
    assert len({pitch for _o, _d, pitch in drone_line}) == 1, drone_line


def check_the_render_seats_the_pedal_off_the_principals_seat_target() -> None:
    """The drone holder re-strikes the pedal, seated nearest the texture's PRINCIPAL seat target (K4: realize_span
    reads the seat, not a fixed rank target): the same plan with that target an octave higher sounds its drone an
    octave higher. Falsifiable against a render that seats the pedal off a constant: both drones would agree."""
    droned, resolved = _probe((HOLDER_DRONE,) * _BARS)
    assert droned.texture is not None
    holder = droned.texture.principal
    lifted = dataclasses.replace(droned, texture=dataclasses.replace(droned.texture, seats=tuple(
        dataclasses.replace(s, target=s.target + 12) if s.part == holder else s for s in droned.texture.seats)))
    low = {n.pitch for n in _render(droned, resolved) if n.voice == holder}
    high = {n.pitch for n in _render(lifted, resolved) if n.voice == holder}
    assert len(low) == 1 and high == {pitch + 12 for pitch in low}, (low, high)


def check_the_stall_detector_is_handed_the_walking_bars(monkeypatch: pytest.MonkeyPatch) -> None:
    """The plan walk, drone, walk, drone over bars 1-4: the detector judges bars 1 and 3 and never a drone bar."""
    handed: list[tuple[int, ...]] = []

    def record(*, bars: tuple[int, ...], **_kwargs: object) -> list[str]:
        handed.append(tuple(bars))
        return []

    monkeypatch.setattr(realize_emit, "bass_rhythm_faults", record)
    spec, resolved = _probe((HOLDER_WALK, HOLDER_DRONE, HOLDER_WALK, HOLDER_DRONE))
    _render(spec, resolved)
    assert handed == [(1, 3)], handed


# ---- must-reject --------------------------------------------------------------------------------------------

def _refused(spec: FigurationSpec, resolved: ResolvedPlan, match: str) -> None:
    with pytest.raises(AssertionError, match=match):
        _render(spec, resolved)


def check_the_render_refuses_a_seeded_pedal_span() -> None:
    """The companion thread runs spun span to spun span only: `companion_seed` declines a span with no spun cell,
    so a seed reaching a pedal span is a caller defect, refused by name."""
    spec, resolved = _probe((HOLDER_WALK,) * _BARS)
    with pytest.raises(AssertionError, match="pedal span at bar 1 was handed a companion seed"):
        _render(spec, resolved, seed=CompanionSeed(decision=SEEDED, pos=21))


def check_the_render_refuses_a_pedal_span_with_no_texture() -> None:
    """Refused by the one read of a planned texture (`span_frame.texture_of`, the parts core's K5), by name."""
    spec, resolved = _probe((HOLDER_WALK,) * _BARS)
    _refused(dataclasses.replace(spec, texture=None), resolved,
             "the span at bar 1 carries no planned texture: .*planner.texture_plan")


def check_the_render_refuses_holders_drawn_at_another_phrase_index() -> None:
    """The plan drew at index 1 (a span before it); the render's plan holds this span alone, at index 0."""
    spec, resolved = _probe((HOLDER_WALK,) * _BARS)
    assert spec.texture is not None
    drifted = dataclasses.replace(spec, texture=dataclasses.replace(spec.texture, phrase_index=1))
    _refused(drifted, resolved, "drawn at the render's phrase index 0 and start bar 1")


def check_the_render_refuses_a_span_moved_after_its_holders_were_drawn() -> None:
    """The same index, another bar: the stream index reads the start bar, so the holders drawn at bar 1 are not
    the render's draw at bar 3."""
    spec, resolved = _probe((HOLDER_WALK,) * _BARS)
    moved = dataclasses.replace(spec, start_bar=3)
    recipe = resolved.span_recipes[1]
    moved_plan = build_resolved_plan(figurations=(moved,), recipes=resolved.recipes,
                                     base_subdivision=recipe.base_subdivision)
    _refused(moved, moved_plan, "drawn at the render's phrase index 0 and start bar 3")


def check_a_pedal_texture_without_holders_and_a_spun_one_with_holders_are_refused() -> None:
    spec, _resolved = _probe((HOLDER_WALK,) * _BARS)
    texture = spec.texture
    assert texture is not None
    with pytest.raises(AssertionError, match="a PEDAL span texture carries its holder per bar"):
        dataclasses.replace(texture, holder_by_bar=(), phrase_index=None, drawn_at_bar=None)
    with pytest.raises(AssertionError, match="a PEDAL span texture carries its holder per bar"):
        dataclasses.replace(texture, drawn_at_bar=None)
    with pytest.raises(AssertionError, match="a PEDAL span texture carries its holder per bar"):
        SpanTexture(seats=texture.seats, principal_family="spun_gesture", strike_rule="strong_beats_and_window_start",
                    runner_above=texture.runner_above, holder_by_bar=texture.holder_by_bar, phrase_index=0,
                    drawn_at_bar=1)
