"""planner.figure_register_trajectory.admitted_shifts: the whole-octave shifts the runner plan may take on a bar
(docs/Tier3_Design/figure_memory.md S3.5 "BarSeat is carried, not re-run"; A.0 R2, R14).

The shift is the BAR's: fill 1 offers a bar's figure the trajectory's own root, and each whole octave off it that is a
compass seat within `REGISTER_LEASH` of the bar's register home -- the leash the trajectory itself obeys, so a shifted
figure never moves the register's home. Each row names what it must reject: a neighbouring octave that is a seat but
too far from home, and one within the leash that the compass offers no seat at. The trajectory's own root is admitted
even outside the leash (it is the register decision, not a shift).
"""
import pytest

from planner.figure_register_trajectory import BarSeat, admitted_shifts


@pytest.mark.parametrize("seat, shifts", [
    # Both neighbouring octaves are seats but 12 from home: the leash (7) admits neither.
    (BarSeat(home=64, seats=(52, 64, 76), chosen=64), (0,)),
    # The octave above is a seat 4 from home: admitted; the octave below is no seat.
    (BarSeat(home=70, seats=(62, 74), chosen=62), (0, 1)),
    # The octave below sits within the leash of home but the compass offers no seat there: refused.
    (BarSeat(home=54, seats=(62, 74), chosen=62), (0,)),
    # The trajectory's own root is admitted even where it sits outside the leash.
    (BarSeat(home=50, seats=(62, 74), chosen=62), (0,)),
], ids=["both-too-far", "above-within", "below-no-seat", "own-root-always"])
def check_admitted_shifts_obey_the_trajectorys_leash(seat: BarSeat, shifts: tuple[int, ...]) -> None:
    assert admitted_shifts(seat=seat) == shifts
