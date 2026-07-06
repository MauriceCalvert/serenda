"""Head -> journey projection (prelude_planner_design.md sections 4b-4c).

The journey -- the list of keys the piece visits -- is the head's outline
blown up to the size of the whole piece (Schenker's hidden repetition). A
triadic head can only touch the home chord's degrees {1, 3, 5}, so its
stations are drawn from {the third's key, the dominant}; they are ordered
rising toward the dominant (the section 6 worked examples: C..G -> C-G-C,
C..E..G -> C-Em-G-C), because the dominant station is what prepares the one
return. Navigability (section 4c) is the journey's total click distance on
the map -- the one number that couples a head's surface to its structure.
"""

from figuration.fortspinnung.engine_library import RegisterProfile
from figuration.fortspinnung.figure import ride_figure
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.keys import Key, clicks
from figuration.fortspinnung.scale import degree_pc, triad

# A station is the key of the diatonic triad on an outline degree; its mode is
# the triad's NATURAL-mode quality (major home: iii minor, V major; minor
# home: III the relative major, v the minor dominant). Degree order = the
# journey order: rising toward the dominant, which lands last before home.
_STATIONS: dict[str, tuple[tuple[int, str], ...]] = {
    "major": ((3, "minor"), (5, "major")),
    "minor": ((3, "major"), (5, "minor")),
}


def head_outline(*, head: HeadGesture, home: Key, reg: RegisterProfile) -> tuple[int, ...]:
    """The chord degrees (of 1/3/5) the head's walk visits on the HOME chord,
    ascending -- the outline that becomes the journey. Uses the engine's own
    rider on the tonic triad at the opening anchor, so the outline is exactly
    the rendered opening's reach."""
    pcs, _ = triad(home.pc, home.mode, 1)
    mids, _ = ride_figure(head, pcs, reg.soprano_anchor, reg)
    degree_of: dict[int, int] = {degree_pc(home.pc, home.mode, d): d for d in (1, 3, 5)}
    return tuple(sorted({degree_of[m % 12] for m in mids}))


def project_journey(*, head: HeadGesture, home: Key, reg: RegisterProfile) -> tuple[Key, ...]:
    """The head's outline blown up into the piece's key list: home, then a
    station per non-tonic outline degree (rising toward the dominant), then
    home. A head that never leaves the tonic degree projects the degenerate
    single-leg journey (home,) -- no modulation, just spin, lock, arrival."""
    visited = set(head_outline(head=head, home=home, reg=reg))
    stations = tuple(Key(degree_pc(home.pc, home.mode, d), m)
                     for d, m in _STATIONS[home.mode] if d in visited)
    return (home,) if not stations else (home, *stations, home)


def navigability(journey: tuple[Key, ...]) -> int:
    """The journey's total travel cost: the sum of click distances between
    consecutive keys (section 4c -- near on the map = cheap; a head whose
    journey lands on nearby keys is well chosen)."""
    assert journey, "navigability needs a journey with at least one key"
    return sum(clicks(a, b) for a, b in zip(journey, journey[1:]))
