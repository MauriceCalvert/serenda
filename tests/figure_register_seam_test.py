"""Falsifiable proof for the #0331 state-bar joint-cost seat choice in ``seated_root``.

A ``state`` bar takes the seat that minimises ``|m - home| + |m - prev|`` -- jointly nearest the
register home and the previous line. The old hard home-leash filtered to +-7 of home and then
broke ties by prev; blind to the inter-span seam, it snapped the register home in one step when a
high ``descend`` span was followed by a plain state span an octave lower (Bb/15 b12: F6 -> E4, 25
st, past the 24-st ceiling). The joint cost spreads that descent and still anchors the register on
home, with no threshold and no special case.

Each check ships the fixture it must REJECT: the pre-change answer (the stranded home seat, i.e.
the leap) is the must-reject case in ``check_stranded_state_seam_takes_joint_cost``.
"""
from fractions import Fraction

from common.domain import FigurationSpec, GestureCell, Instrument, Scoring
from common.testing.dto_builders import a_seat_targets
from planner.figure_register_trajectory import (
    REGISTER_LEASH, seated_root, plan_bar_seats, plan_figure_register, stamp_figure_register,
)
from tests.surface_fixtures import am_grid


def _two_voice_scoring() -> Scoring:
    """The prelude's texture: one high voice (0) and one low voice (1), so a span led by the bass
    part (1) resolves its figure to a DISTINCT low voice from one led by the soprano part (0) -- what
    makes a carrier swap a swap. The 4-voice consort fixture collapses both leads onto one voice and cannot."""
    def inst(name: str) -> Instrument:
        return Instrument(
            name=name, sounding_low=29, sounding_high=89, written_low=29, written_high=89,
            transposition=0, monophonic=False, body="harpsichord", stem="harpsichord", gm_program=6,
        )
    return Scoring(assignments={0: inst("hi"), 1: inst("lo")})


def _seats(*midis: int) -> tuple[tuple[int, int], ...]:
    """Octave seats as ``seated_root`` consumes them: (octave, midi); only midi is read."""
    return tuple((i, m) for i, m in enumerate(midis))


def check_stranded_state_seam_takes_joint_cost():
    """The exact Bb/15 b12 shape: home 64, seats C4=60 and C5=72, previous line at 82. The old
    leash held only C4=60 (|72-64|=8 > 7) and returned it -- a 25-st snap from the F6 close. The
    joint cost takes C5=72: |72-64|+|72-82| = 18 < |60-64|+|60-82| = 26. MUST REJECT 60."""
    chosen = seated_root(seats=_seats(60, 72), home=64, prev=82, marching=False)
    assert chosen == 72, f"stranded state seam must take 72 by joint cost, got {chosen}"


def check_settled_state_bar_takes_home():
    """When the previous line already sits near home the joint cost's minimum IS the home seat --
    the register does not wander. home 64, seats 60/72, prev 62: |60-64|+|60-62| = 6 beats
    |72-64|+|72-62| = 18 -> 60 (home), the same seat the old leash-and-tiebreak returned."""
    chosen = seated_root(seats=_seats(60, 72), home=64, prev=62, marching=False)
    assert chosen == 60, f"settled state bar must return to home 60, got {chosen}"


def check_state_register_returns_home_after_a_high_seam():
    """No runaway: a seat far from home wins only WHILE prev is far from home. Bar A (prev 82,
    seats 60/72) takes 72; feed that as prev to bar B whose harmony now offers 58/70 near home 64
    -- bar B takes 70 (|70-64|+|70-72| = 8 < |58-64|+|58-72| = 20), i.e. it steps back toward
    home rather than holding the height. A pure prev-follow would keep 72's octave."""
    a = seated_root(seats=_seats(60, 72), home=64, prev=82, marching=False)
    b = seated_root(seats=_seats(58, 70), home=64, prev=a, marching=False)
    assert (a, b) == (72, 70), f"expected register to step home (72 -> 70), got {(a, b)}"


def check_marching_bar_holds_its_statement_not_prev():
    """A marching (develop) bar states its register home-first and is bounded by the home-leash;
    it must not chase prev to an out-of-leash seat. home 76, seats 70/82/94, prev 94: 94 is
    outside the leash (|94-76|=18) so it is inadmissible however close to prev; among 70/82 the
    home tie breaks to the one nearer prev -> 82. MUST REJECT 94 (the prev-chasing seat)."""
    chosen = seated_root(seats=_seats(70, 82, 94), home=76, prev=94, marching=True)
    assert chosen == 82, f"marching bar must hold home-leash (82), got {chosen}"
    assert abs(chosen - 76) <= REGISTER_LEASH


def check_first_bar_opens_at_home():
    """prev None -> the piece's first figure bar opens at its home, nearest-seat-to-home."""
    chosen = seated_root(seats=_seats(58, 70), home=64, prev=None, marching=False)
    assert chosen == 58


# The two parts of the fixture scoring (a part index IS its voice): the high soprano and the low bass.
_SOPRANO: int = 0
_BASS: int = 1


def _spun(start: int, part: int) -> FigurationSpec:
    """One single-bar spun span led by *part*, cell tiny so the seat window is wide."""
    return FigurationSpec(
        start_bar=start, bars=1, from_key="Am", progression=(1,),
        lead_part=part, spun_cell=GestureCell(intervals=(2, 2), durations=(Fraction(1, 8),) * 3),
        spun_develop=None,
    )


def _spun_dev(start: int, part: int, develop: str, bars: int = 1) -> FigurationSpec:
    """A *bars*-long spun DEVELOP span (rosalia) led by *part*."""
    return FigurationSpec(
        start_bar=start, bars=bars, from_key="Am", progression=(1,) * bars,
        lead_part=part, spun_cell=GestureCell(intervals=(2, 2), durations=(Fraction(1, 8),) * 3),
        spun_develop=develop,
    )


def check_swap_opening_develop_span_suppresses_the_lift_whole_span(monkeypatch):
    """#0333 Part 1: a develop span that OPENS at a carrier swap seats at its runner's PLAIN seat target
    (``span_frame.seat_target``, K4) -- NOT that target + ``DEVELOP_HOME_LIFT`` -- for the WHOLE span,
    and its ENTRY bar takes the joint cost (``marching`` False) rather than the home-first marching
    rule; its continuation bars keep the marching rule at that plain home. The lift is a within-hand register statement and
    yields to continuity where the hand changes (corpus: the incoming figure opens in the incoming
    voice's own neighbourhood, never a register above it).

    Over [soprano-descend, bass-state, soprano-descend x2] the second soprano span opens at a swap.
    A recorder returns each bar's home so the ``(home, marching)`` the plan hands ``seated_root``
    is legible (the seat arithmetic is proven above). Bar 1 (not a swap) keeps the +12 lift (76,
    marching); bar 2 is the bass state swap (52, joint); bar 3 is the SWAP ENTRY -- home 64
    (UNLIFTED) and joint cost; bar 4 is the continuation -- home 64 (still unlifted, WHOLE span)
    and marching. MUST REJECT the old (76, True) at bar 3 (the lifted home that opened Bb/15 b10 an
    octave high, the +19 tear) and a re-lifted (76, ...) at bar 4."""
    seen: list[tuple[int, bool]] = []

    def _recorder(*, seats, home, prev, marching):
        seen.append((home, marching))
        return home

    monkeypatch.setattr(
        "planner.figure_register_trajectory.seated_root", _recorder)
    plan_figure_register(
        figurations=[_spun_dev(1, _SOPRANO, "descend"), _spun(2, _BASS),
                     _spun_dev(3, _SOPRANO, "descend", bars=2)],
        harmonic_grid=am_grid(bars=4, bl=Fraction(1)), scoring=_two_voice_scoring(),
        bar_length=Fraction(1), total_bars=4, seat_targets=a_seat_targets(),
    )
    assert seen == [(76, True), (52, False), (64, False), (64, True)], (
        f"swap-opening develop must suppress the lift for the WHOLE span and take the joint cost "
        f"at the entry; got {seen} -- the old behaviour lifts bar 3 to (76, True)")


def check_bar_seats_record_the_decision_the_trajectory_states(monkeypatch):
    """`plan_bar_seats` is the one statement of each spun bar's register decision, read by the trajectory and by
    the figure entry fill 1 plans (praeludium_figure_entry.md; `planner.spun_runner_entry`, figure_memory.md S3.5):
    per bar, the home handed to ``seated_root``, the compass seats, and the root chosen, which IS the trajectory's
    target. Over the swap fixture above the homes are 76, 52, 64, 64. MUST REJECT a lifted 76 recorded at bar 3 -- a
    home the seat did not use would let the entry plan admit octaves around the wrong register."""
    monkeypatch.setattr(
        "planner.figure_register_trajectory.seated_root", lambda *, seats, home, prev, marching: home)
    kwargs = dict(
        figurations=[_spun_dev(1, _SOPRANO, "descend"), _spun(2, _BASS), _spun_dev(3, _SOPRANO, "descend", bars=2)],
        harmonic_grid=am_grid(bars=4, bl=Fraction(1)), scoring=_two_voice_scoring(),
        bar_length=Fraction(1), total_bars=4, seat_targets=a_seat_targets())
    seats = plan_bar_seats(**kwargs)
    assert [(bar, s.home, s.chosen) for bar, s in sorted(seats.items())] == [
        (1, 76, 76), (2, 52, 52), (3, 64, 64), (4, 64, 64)], seats
    assert all(s.seats for s in seats.values()), seats
    assert tuple(seats[bar].chosen for bar in sorted(seats)) == plan_figure_register(**kwargs)


def check_the_stamp_hands_on_the_decision_its_trajectory_states():
    """C5 (figure_memory.md S3.5): `stamp_figure_register` returns, beside the stamped spans, the very per-bar
    decision it stamped them from -- the `BarSeat` fill 1's voice-led entry shifts each bar on, never re-run. Every
    span carries one trajectory, and each spun bar's target IS its seat's chosen root."""
    figurations = [_spun_dev(1, _SOPRANO, "descend"), _spun(2, _BASS), _spun_dev(3, _SOPRANO, "descend", bars=2)]
    common = dict(figurations=figurations, harmonic_grid=am_grid(bars=4, bl=Fraction(1)),
                  scoring=_two_voice_scoring(), total_bars=4, seat_targets=a_seat_targets())
    spans, seats = stamp_figure_register(**common, metre=(4, 4))
    assert seats == plan_bar_seats(**common, bar_length=Fraction(1))
    targets = spans[0].gait_variant.register_targets
    assert all(fg.gait_variant.register_targets == targets for fg in spans)
    assert {bar: targets[bar - 1] for bar in seats} == {bar: s.chosen for bar, s in seats.items()}


def check_continuity_is_keyed_per_voice_across_a_carrier_swap(monkeypatch):
    """#0333: at a carrier swap the figure changes HANDS, and each hand must continue from ITS
    OWN previous bar, not the outgoing hand's seat. Traced at the data-flow the change owns: over
    [soprano, bass, soprano] the `prev` fed to the second soprano bar must be the FIRST soprano
    bar's own seat, not the intervening bass bar's. A recorder stands in for `seated_root`,
    returning each bar's home (soprano 64, bass 52 -- distinct) so the threaded `prev` is legible;
    the seat arithmetic is proven separately above. MUST REJECT a global thread, which would feed
    the bass's 52 into bar 3."""
    seen_prev: list[int | None] = []

    def _recorder(*, seats, home, prev, marching):
        seen_prev.append(prev)
        return home

    monkeypatch.setattr(
        "planner.figure_register_trajectory.seated_root", _recorder)
    plan_figure_register(
        figurations=[_spun(1, _SOPRANO), _spun(2, _BASS), _spun(3, _SOPRANO)],
        harmonic_grid=am_grid(bars=3, bl=Fraction(1)), scoring=_two_voice_scoring(),
        bar_length=Fraction(1), total_bars=3, seat_targets=a_seat_targets(),
    )
    assert seen_prev == [None, None, 64], (
        f"bar 3 (soprano) must continue the SOPRANO's own seat (64), not the bass's (52); the "
        f"prev threaded per bar was {seen_prev} -- a global thread would give [None, None, 52]")
