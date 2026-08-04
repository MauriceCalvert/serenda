"""Falsifiable tests for the planned per-bar figure register trajectory (#0229, #0244).

The claim under test is narrow and measurable: the PLANNER, not a per-bar argmin, decides which
octave each bar's figure sits in; the seat obeys it exactly; and it does so by a stated rule
that differs observably from the argmin it replaces, without moving the register's home.

Corrected 2026-08-03: this docstring previously said the claim was that the trajectory "takes
FEWER octave events than the argmin it replaces", and named a load-bearing check
``check_the_trajectory_takes_fewer_octave_events_than_the_argmin_it_replaces`` that does not
exist in this file and never did. The module under test disclaims that claim in terms -- "this
module is NOT justified by a metric win, and must not be defended as one" -- so the docstring
was asserting the opposite of the thing it tests.

Each check names what would falsify it, and the ranking checks carry anti-vacuity guards
because their fixture HAS decayed under them once: on 2026-08-03 three of these checks were red
on `master`, every one of them reporting a fixture that no longer exercised the rule rather than
a rule that had broken. The guards are the reason that was visible instead of silent.
"""
import dataclasses
from fractions import Fraction

import pytest

from driver import compose
from figuration._skeleton import (
    _root_degree_in_frame, key_pos_midi, octave_seats, voice_base_pos,
)
from figuration.figuration_span_frame import span_roles
from figuration.figuration_spun_seat import _bar_bases, _cell_reach, _fig_seat_window
from common import voice_layout
from planner.figure_register_trajectory import _REGISTER_LEASH, _DEVELOP_HOME_LIFT
from theory.grid_harmony import slot_at

# The one fixture that exercises the RANKING, and the reason it had to be added. Measured
# 2026-08-03 over both shipped pieces: NEITHER contains a single develop span, and
# prelude_fortspinnung 1001/C offers the leash no choice on any of its 26 spun bars (leash-size
# histogram {0: 9, 1: 17}). So the three checks that read the ranking or the develop lift were
# proving nothing and their own anti-vacuity guards had gone red on `master` -- the fixture had
# decayed under it, which is exactly what those guards exist to report. Their instruction is
# "widen the fixture rather than the leash", so the fixture is widened here.
#
# This invention was chosen by measurement, not by name: 22 spun bars, develop values
# {None, ascend, descend}, and two-seat bars at 16 and 17 (in place) and 26 (marching), so both
# branches of the rule are observable on one piece.
_INVENTION: tuple[dict, int] = (
    {"genre": "invention_schedule", "seed": 1010, "home_key": "D"}, 30)

_PIECES = [
    ({"genre": "prelude_fortspinnung", "seed": 1001, "home_key": "C"}, 30),
    ({"genre": "wtc_prelude", "seed": 1000, "home_key": "G"}, 30),
    _INVENTION,
]

# The ranking checks run only where the leash is measured to offer a choice at all. Running them
# on a piece that offers none does not weaken them, it silences them.
_CHOICE_PIECES = [
    ({"genre": "wtc_prelude", "seed": 1000, "home_key": "G"}, 30),
    _INVENTION,
]


def _composed(brief: dict, bars: int):
    return compose(brief_dict=brief, output_dir=None, total_bars=bars,
                   trace=False, humanise_profile=None)


def _spun_bars(r):
    """(spec, roles, bar, seats, planned target) for every bar a figure actually spins."""
    layout = voice_layout.from_scoring(scoring=r.scoring)
    for spec in r.plan.figurations:
        if spec.spun_cell is None:
            continue
        roles = span_roles(spec=spec, layout=layout)
        up, down = _cell_reach(spec.spun_cell.intervals)
        max_offset, seat_low, seat_high = _fig_seat_window(
            fig_inst=r.scoring.assignments[roles.fig_voice], up=up, down=down)
        for bar in range(spec.start_bar, spec.start_bar + spec.bars):
            slot = slot_at(grid=r.plan.harmonic_grid, onset=(bar - 1) * r.plan.bar_length)
            seats = octave_seats(
                _root_degree_in_frame(slot=slot, frame_key=spec.from_key),
                spec.from_key, max_offset, seat_low, seat_high)
            yield (spec, roles, bar, seats,
                   spec.gait_variant.register_targets[bar - 1])


@pytest.mark.parametrize("brief,bars", _PIECES)
def check_the_trajectory_spans_the_whole_piece(brief, bars):
    """Absolute-bar indexed, one entry per bar, stamped on EVERY span -- the contract
    ``fig_register_target`` asserts. Falsifiable: a per-span trajectory, or one sized to the
    body rather than the piece, indexes out of range at the last bar."""
    r = _composed(brief, bars)
    for spec in r.plan.figurations:
        assert spec.gait_variant is not None, f"span at bar {spec.start_bar} carries no carrier"
        assert len(spec.gait_variant.register_targets) == r.plan.total_bars, (
            f"span at bar {spec.start_bar}: {len(spec.gait_variant.register_targets)} targets "
            f"for {r.plan.total_bars} bars")


@pytest.mark.parametrize("brief,bars", _PIECES)
def check_every_target_names_a_seat_the_renderer_will_actually_take(brief, bars):
    """The plan states an EXACT root MIDI, so ``voice_base_pos``'s argmin has a zero-distance
    winner and no decision left. This is what #0229's cut 2 lacked: a band computed elsewhere
    was silently overruled in 35 of 60 pieces without moving one fault.

    Falsifiable twice over: a target that is not one of the bar's seats leaves the argmin free
    to pick another octave, and the second assertion catches exactly that by re-running the
    renderer's own seat and demanding it land on the planned pitch."""
    r = _composed(brief, bars)
    for spec, roles, bar, seats, target in _spun_bars(r):
        assert target in [m for _o, m in seats], (
            f"bar {bar}: target {target} is not a seat; available {[m for _o, m in seats]}")
        up, down = _cell_reach(spec.spun_cell.intervals)
        max_offset, seat_low, seat_high = _fig_seat_window(
            fig_inst=r.scoring.assignments[roles.fig_voice], up=up, down=down)
        pos = voice_base_pos(
            slot=slot_at(grid=r.plan.harmonic_grid, onset=(bar - 1) * r.plan.bar_length),
            frame_key=spec.from_key, target_midi=target, max_offset=max_offset,
            inst_low=seat_low, inst_high=seat_high)
        seated = key_pos_midi(key=spec.from_key)(pos)
        assert seated == target, (
            f"bar {bar}: the seat took {seated} against the planned {target}")


@pytest.mark.parametrize("brief,bars", _PIECES)
def check_the_register_home_never_moves(brief, bars):
    """The ear's standing ruling (#0244): a running spun bass lives IN THE BASS, and the fix
    for its wander must not raise the mean. Every planned target therefore sits within the
    leash of its role's own register target -- unless the compass admitted no such seat, which
    is the compass deciding, not the plan drifting.

    Falsifiable: the span-centred seat that Bob rejected twice put the bass a half-cell above
    its target, which is 6 semitones on the reported cell and would still pass at a leash of 7 --
    so this is asserted per bar against the ROLE's target, which that cut moved and this does
    not."""
    r = _composed(brief, bars)
    for spec, roles, bar, seats, target in _spun_bars(r):
        home = roles.fig_target + _DEVELOP_HOME_LIFT.get(spec.spun_develop, 0)
        inside = [m for _o, m in seats if abs(m - home) <= _REGISTER_LEASH]
        assert abs(target - home) <= _REGISTER_LEASH or not inside, (
            f"bar {bar}: target {target} is {abs(target - home)} st from its {spec.lead_role} "
            f"home {home} while {inside} was available inside the leash")


@pytest.mark.parametrize("brief,bars", _PIECES)
def check_the_register_only_jumps_where_the_home_moves(brief, bars):
    """Finding #0175's property, restated on the PLAN and restated CORRECTLY. The figure's
    register may not wander between bars -- but it MUST move where the form says so, and the
    form says so in exactly one way: the home changed. A carrier swap hands the figure to the
    other hand (soprano home 64 <-> bass home 52), and a develop chunk opens an octave off its
    role target; both are deliberate octave events, and the first is invertible counterpoint,
    which the shipped ``check_figure_has_no_gross_register_leap`` already exempts on the ground
    that no single hand plays the interval.

    So: while the home holds, the register is leashed to it and two adjacent bars cannot differ
    by more than the leash's own width. Falsifiable, and it caught a real error in its own first
    draft (which asserted the bound across a carrier swap and reported the swap as a defect)."""
    r = _composed(brief, bars)
    rows = [(bar, roles.fig_voice,
             roles.fig_target + _DEVELOP_HOME_LIFT.get(spec.spun_develop, 0), t)
            for spec, roles, bar, _seats, t in _spun_bars(r)]
    held = 0
    for (b0, v0, h0, t0), (b1, v1, h1, t1) in zip(rows, rows[1:]):
        if b1 != b0 + 1 or (v0, h0) != (v1, h1):
            continue
        held += 1
        assert abs(t1 - t0) <= 2 * _REGISTER_LEASH, (
            f"bars {b0}->{b1}: the register moves {abs(t1 - t0)} st while its home holds at "
            f"{h0} -- the leash is +-{_REGISTER_LEASH}, so this cannot be the plan's doing")
    assert held >= 5, f"only {held} same-home bar seams in this piece; the check proved little"


@pytest.mark.parametrize("brief,bars", _CHOICE_PIECES)
def check_an_in_place_bar_prefers_continuity_wherever_the_leash_offers_a_choice(brief, bars):
    """THE rule, asserted where it can actually be observed, on the bars it governs. Wherever the
    leash admits TWO seats -- 15.2% of spun bars, measured -- a bar whose span rotates IN PLACE
    (no ``spun_develop``) must take the one nearer the previous bar's register, not the one
    nearer the target. That is the entire behavioural difference between this and the argmin it
    replaces, and it is what makes the octave planned rather than an accident of the chord root's
    pitch class.

    A MARCHING bar is excluded because the rule genuinely reverses there, not to make this check
    pass: see ``check_a_marching_bar_prefers_its_home_over_continuity``, which asserts the other
    branch on the same fixture and would fail if the reversal had merely been dropped.

    Deliberately NOT asserted as a statistic. The aggregate smoothing is small (the seat's
    octave-event rate goes 0.329 -> 0.314 over 36 pieces, and its median per-bar move does not
    move at all, because 5 semitones is the falling-fifths root motion and no octave choice
    touches it). A test demanding a per-piece metric win would be asserting something this
    mechanism cannot deliver -- which is exactly the trap that produced five refused cuts on
    #0229 already.

    Falsifiable: an argmin-to-a-constant fails at the first two-seat bar, and the closing
    assertion stops the check going vacuous if the leash ever narrows to no choice at all."""
    r = _composed(brief, bars)
    choices = 0
    prev: int | None = None
    for spec, roles, bar, seats, target in _spun_bars(r):
        home = roles.fig_target + _DEVELOP_HOME_LIFT.get(spec.spun_develop, 0)
        leashed = [m for _o, m in seats if abs(m - home) <= _REGISTER_LEASH]
        if prev is not None and len(leashed) >= 2 and spec.spun_develop is None:
            choices += 1
            want = min(leashed, key=lambda m: (abs(m - prev), abs(m - home), m))
            assert target == want, (
                f"bar {bar}: two seats {leashed} inside the leash of {home}: the plan took "
                f"{target} where continuity with {prev} wanted {want}")
        prev = target
    assert choices, (
        "no in-place bar in this piece offered the leash a choice, so the check proved nothing "
        "-- the rule is untested here; widen the fixture rather than the leash")


@pytest.mark.parametrize("brief,bars", [_INVENTION])
def check_a_marching_bar_prefers_its_home_over_continuity(brief, bars):
    """The other branch. A ``develop`` span does not rotate in place, it MARCHES: its close sits
    up to ``2 * (down_reach + cushion)`` semitones from its head, so threading continuity through
    HEADS optimises a quantity neither the ear nor ``physical_leap`` reads, and it can drop a
    descending span into the very octave ``_DEVELOP_HOME_LIFT`` exists to keep it out of. Where
    the bar marches the lift is the register STATEMENT and continuity is its tie-break.

    Falsifiable three ways, which is the point of the third assertion. (1) A plan that ranked
    continuity first fails at the first marching two-seat bar. (2) ``assert marching`` stops the
    check going vacuous if the fixture ever loses its develop spans -- which is exactly how the
    three checks around this one went red on `master`. (3) ``assert disagreed`` requires that on
    this fixture the two rankings actually DISAGREE somewhere, so the check cannot pass by the
    two branches happening to want the same seat: it fails if the reversal is deleted."""
    r = _composed(brief, bars)
    marching = 0
    disagreed = 0
    prev: int | None = None
    for spec, roles, bar, seats, target in _spun_bars(r):
        home = roles.fig_target + _DEVELOP_HOME_LIFT.get(spec.spun_develop, 0)
        leashed = [m for _o, m in seats if abs(m - home) <= _REGISTER_LEASH]
        if prev is not None and len(leashed) >= 2 and spec.spun_develop is not None:
            marching += 1
            want = min(leashed, key=lambda m: (abs(m - home), abs(m - prev), m))
            other = min(leashed, key=lambda m: (abs(m - prev), abs(m - home), m))
            disagreed += want != other
            assert target == want, (
                f"bar {bar}: a {spec.spun_develop} span with two seats {leashed} inside the "
                f"leash of its lifted home {home} took {target}; the home wanted {want}")
        prev = target
    assert marching, (
        "no marching bar in this piece offered the leash a choice, so the check proved nothing "
        "-- widen the fixture rather than the rule")
    assert disagreed, (
        f"the two rankings agreed on all {marching} marching two-seat bars, so this fixture "
        f"cannot tell them apart and the check would pass with the reversal deleted -- widen "
        f"the fixture")


def check_a_develop_span_opens_an_octave_away_from_its_plain_home():
    """The develop opening lift moved from the seat to the plan (#0229 item 3): a descend span
    opens an octave HIGH and marches down, an ascend the mirror. Falsifiable: a lift left
    behind in ``_bar_bases`` would double-count it, and a lift dropped entirely would seat a
    descend at the mid-register root, which the operator's ear rejected on 2026-07-15.

    Repointed 2026-08-03 from prelude_fortspinnung 1001/C, which no longer plans a develop span
    at all -- its own ``assert moved`` had gone red, correctly reporting a decayed fixture."""
    r = _composed(*_INVENTION)
    moved: list[int] = []
    for spec, roles, bar, seats, target in _spun_bars(r):
        if spec.spun_develop is None:
            continue
        lifted = roles.fig_target + _DEVELOP_HOME_LIFT[spec.spun_develop]
        inside = [m for _o, m in seats if abs(m - lifted) <= _REGISTER_LEASH]
        assert abs(target - lifted) <= _REGISTER_LEASH or not inside, (
            f"bar {bar}: a {spec.spun_develop} span seated at {target}, {abs(target - lifted)} "
            f"st from its lifted home {lifted}, while {inside} was inside the leash")
        if abs(target - roles.fig_target) > _REGISTER_LEASH:
            moved.append(bar)
    assert moved, (
        "no develop bar sits outside the leash of its PLAIN home, so the lift moved nothing "
        "and this check proved nothing -- either the lift was dropped or the seed has no "
        "develop span with headroom")


def check_a_develop_span_without_a_trajectory_is_refused():
    """The reject fixture for the seat's own guard. With the lift now planned, a develop span
    that reaches the renderer carrying no trajectory would open at the plain target and march
    from the wrong end -- silently. It must throw instead.

    Repointed 2026-08-03 with its sibling above, for the same reason: there was no develop span
    left to strip, so ``assert spec is not None`` was firing."""
    r = _composed(*_INVENTION)
    layout = voice_layout.from_scoring(scoring=r.scoring)
    spec = next((s for s in r.plan.figurations if s.spun_develop is not None), None)
    assert spec is not None, "no develop span to strip -- the fixture proved nothing"
    stripped = dataclasses.replace(spec, gait_variant=None)
    roles = span_roles(spec=stripped, layout=layout)
    up, down = _cell_reach(stripped.spun_cell.intervals)
    with pytest.raises(AssertionError, match="register trajectory"):
        _bar_bases(
            slot=slot_at(grid=r.plan.harmonic_grid,
                         onset=(stripped.start_bar - 1) * r.plan.bar_length),
            spec=stripped, bar=stripped.start_bar, roles=roles, frame_key=stripped.from_key,
            fig_inst=r.scoring.assignments[roles.fig_voice],
            sup_inst=r.scoring.assignments[roles.walk_voice], up=up, down=down,
        )


def check_the_trajectory_is_deterministic():
    """A005: the plan is integer arithmetic over the cell, the grid and the scoring -- no RNG.
    Two composes of the same seed must produce the identical trajectory. Falsifiable: a draw
    anywhere in the walk would diverge."""
    a = _composed({"genre": "prelude_fortspinnung", "seed": 1001, "home_key": "C"}, 30)
    b = _composed({"genre": "prelude_fortspinnung", "seed": 1001, "home_key": "C"}, 30)
    assert (a.plan.figurations[0].gait_variant.register_targets
            == b.plan.figurations[0].gait_variant.register_targets)
    assert isinstance(a.plan.bar_length, Fraction)
