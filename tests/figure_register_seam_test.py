"""Falsifiable proof for the #0331 state-bar joint-cost seat choice in ``_seated_root``.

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
from planner.figure_register_trajectory import (
    _REGISTER_LEASH, _seated_root, plan_figure_register,
)
from tests.surface_fixtures import am_grid


def _two_voice_scoring() -> Scoring:
    """The prelude's texture: one high voice (0) and one low voice (1), so a `bass`-led span
    resolves its figure to a DISTINCT low voice from a `soprano`-led one -- what makes a carrier
    swap a swap. The 4-voice consort fixture collapses both leads onto one voice and cannot."""
    def inst(name: str) -> Instrument:
        return Instrument(
            name=name, sounding_low=29, sounding_high=89, written_low=29, written_high=89,
            transposition=0, monophonic=False, body="harpsichord",
        )
    return Scoring(assignments={0: inst("hi"), 1: inst("lo")},
                   preferences={0: "high", 1: "low"})


def _seats(*midis: int) -> tuple[tuple[int, int], ...]:
    """Octave seats as ``_seated_root`` consumes them: (octave, midi); only midi is read."""
    return tuple((i, m) for i, m in enumerate(midis))


def check_stranded_state_seam_takes_joint_cost():
    """The exact Bb/15 b12 shape: home 64, seats C4=60 and C5=72, previous line at 82. The old
    leash held only C4=60 (|72-64|=8 > 7) and returned it -- a 25-st snap from the F6 close. The
    joint cost takes C5=72: |72-64|+|72-82| = 18 < |60-64|+|60-82| = 26. MUST REJECT 60."""
    chosen = _seated_root(seats=_seats(60, 72), home=64, prev=82, marching=False)
    assert chosen == 72, f"stranded state seam must take 72 by joint cost, got {chosen}"


def check_settled_state_bar_takes_home():
    """When the previous line already sits near home the joint cost's minimum IS the home seat --
    the register does not wander. home 64, seats 60/72, prev 62: |60-64|+|60-62| = 6 beats
    |72-64|+|72-62| = 18 -> 60 (home), the same seat the old leash-and-tiebreak returned."""
    chosen = _seated_root(seats=_seats(60, 72), home=64, prev=62, marching=False)
    assert chosen == 60, f"settled state bar must return to home 60, got {chosen}"


def check_state_register_returns_home_after_a_high_seam():
    """No runaway: a seat far from home wins only WHILE prev is far from home. Bar A (prev 82,
    seats 60/72) takes 72; feed that as prev to bar B whose harmony now offers 58/70 near home 64
    -- bar B takes 70 (|70-64|+|70-72| = 8 < |58-64|+|58-72| = 20), i.e. it steps back toward
    home rather than holding the height. A pure prev-follow would keep 72's octave."""
    a = _seated_root(seats=_seats(60, 72), home=64, prev=82, marching=False)
    b = _seated_root(seats=_seats(58, 70), home=64, prev=a, marching=False)
    assert (a, b) == (72, 70), f"expected register to step home (72 -> 70), got {(a, b)}"


def check_marching_bar_holds_its_statement_not_prev():
    """A marching (develop) bar states its register home-first and is bounded by the home-leash;
    it must not chase prev to an out-of-leash seat. home 76, seats 70/82/94, prev 94: 94 is
    outside the leash (|94-76|=18) so it is inadmissible however close to prev; among 70/82 the
    home tie breaks to the one nearer prev -> 82. MUST REJECT 94 (the prev-chasing seat)."""
    chosen = _seated_root(seats=_seats(70, 82, 94), home=76, prev=94, marching=True)
    assert chosen == 82, f"marching bar must hold home-leash (82), got {chosen}"
    assert abs(chosen - 76) <= _REGISTER_LEASH


def check_first_bar_opens_at_home():
    """prev None -> the piece's first figure bar opens at its home, nearest-seat-to-home."""
    chosen = _seated_root(seats=_seats(58, 70), home=64, prev=None, marching=False)
    assert chosen == 58


def _spun(start: int, role: str) -> FigurationSpec:
    """One single-bar spun span leading in *role*, cell tiny so the seat window is wide."""
    return FigurationSpec(
        start_bar=start, bars=1, from_key="Am", lead_voice=0, progression=(1,),
        lead_role=role, spun_cell=GestureCell(intervals=(2, 2), durations=(Fraction(1, 8),) * 3),
        spun_develop=None,
    )


def check_continuity_is_keyed_per_voice_across_a_carrier_swap(monkeypatch):
    """#0333: at a carrier swap the figure changes HANDS, and each hand must continue from ITS
    OWN previous bar, not the outgoing hand's seat. Traced at the data-flow the change owns: over
    [soprano, bass, soprano] the `prev` fed to the second soprano bar must be the FIRST soprano
    bar's own seat, not the intervening bass bar's. A recorder stands in for `_seated_root`,
    returning each bar's home (soprano 64, bass 52 -- distinct) so the threaded `prev` is legible;
    the seat arithmetic is proven separately above. MUST REJECT a global thread, which would feed
    the bass's 52 into bar 3."""
    seen_prev: list[int | None] = []

    def _recorder(*, seats, home, prev, marching):
        seen_prev.append(prev)
        return home

    monkeypatch.setattr(
        "planner.figure_register_trajectory._seated_root", _recorder)
    plan_figure_register(
        figurations=[_spun(1, "soprano"), _spun(2, "bass"), _spun(3, "soprano")],
        harmonic_grid=am_grid(bars=3, bl=Fraction(1)), scoring=_two_voice_scoring(),
        bar_length=Fraction(1), total_bars=3,
    )
    assert seen_prev == [None, None, 64], (
        f"bar 3 (soprano) must continue the SOPRANO's own seat (64), not the bass's (52); the "
        f"prev threaded per bar was {seen_prev} -- a global thread would give [None, None, 52]")
