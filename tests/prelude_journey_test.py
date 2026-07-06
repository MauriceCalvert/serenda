"""Head -> journey projection, the map, and the generated head space
(docs/Tier4_Specs/prelude_planner.md; design sections 4b-4c and 10). The two
worked examples of design section 6 are pinned: a tonic-and-fifth head
projects home-dominant-home; a head that also reaches the third grows the
middle station. Falsifiable: a wrong station table or click metric trips the
exact journeys and costs asserted here."""

from fractions import Fraction

from figuration.fortspinnung.engine_library import load_register
from figuration.fortspinnung.head_space import enumerate_heads
from figuration.fortspinnung.heads import HeadGesture
from figuration.fortspinnung.journey import head_outline, navigability, project_journey
from figuration.fortspinnung.keys import Key, clicks, dominant_pc, fifths_index

_REG = load_register("low")
_C = Key(0, "major")


def _head(name: str, ivs: tuple[int, ...]) -> HeadGesture:
    return HeadGesture(name=name, notes=len(ivs) + 1, intervals_raw=ivs,
                       rhythm=(Fraction(1, 16),) * (len(ivs) + 1))


def check_map_positions_and_clicks() -> None:
    """The circle of fifths: C/Am at 0, sharps positive, minor via relative;
    the design's section-4c distances hold (C-G cheap, C-D/C-E far, C-Em free)."""
    assert fifths_index(_C) == 0 and fifths_index(Key(7, "major")) == 1
    assert fifths_index(Key(5, "major")) == -1 and fifths_index(Key(9, "minor")) == 0
    assert fifths_index(Key(4, "minor")) == 1 and fifths_index(Key(2, "minor")) == -1
    assert clicks(_C, Key(7, "major")) == 1 and clicks(_C, Key(2, "major")) == 2
    assert clicks(_C, Key(4, "major")) == 4 and clicks(_C, Key(4, "minor")) == 1
    assert dominant_pc(_C) == 7 and dominant_pc(Key(9, "minor")) == 4


def check_fifth_head_projects_home_dominant_home() -> None:
    """Design section 6 worked example: a head bouncing tonic-and-fifth
    (outline C..G) blows up to home -> dominant -> home, at total cost 2."""
    head = _head("fifth", (-10, 10, -10, 10))
    assert head_outline(head=head, home=_C, reg=_REG) == (1, 5)
    journey = project_journey(head=head, home=_C, reg=_REG)
    assert journey == (_C, Key(7, "major"), _C), f"got {journey}"
    assert navigability(journey) == 2


def check_third_reaching_head_grows_the_middle_station() -> None:
    """Design section 6 richer variant: reaching the third as well inserts the
    iii-region station before the dominant (C -> Em -> G -> C), still cheap."""
    head = _head("third_fifth", (10, -10, 10, -10))
    journey = project_journey(head=head, home=_C, reg=_REG)
    assert journey == (_C, Key(4, "minor"), Key(7, "major"), _C), f"got {journey}"
    assert navigability(journey) == 2


def check_minor_home_stations_use_natural_qualities() -> None:
    """In a minor home the third's station is the RELATIVE MAJOR and the
    dominant station is the MINOR dominant (natural qualities, not the
    harmonic-minor chord qualities). Uses a head whose A-minor outline reaches
    BOTH 3 and 5 -- the outline is key-dependent (section 10), so the fifth-
    only head of the C-major test does not reach the third here."""
    home = Key(9, "minor")
    journey = project_journey(head=_head("third_fifth_am", (10, 10, -10, -10)),
                              home=home, reg=_REG)
    assert journey == (home, Key(0, "major"), Key(4, "minor"), home), f"got {journey}"


def check_generated_space_is_exhaustive_and_deterministic() -> None:
    """Section 10: the STEPWISE head space (the classic-rider default) is exactly
    5^(N-1) running-16th patterns in base-5 counting order, encoded in the mined
    raw units."""
    heads = enumerate_heads(notes=5)
    assert len(heads) == 5 ** 4 and heads[0].name == "gen5_0000"
    assert all(h.rhythm == (Fraction(1, 16),) * 5 for h in heads[:8])
    assert {iv for h in heads for iv in h.intervals_raw} == {-10, -5, 0, 5, 10}
    assert len(enumerate_heads(notes=6)) == 5 ** 5


def check_leaping_space_adds_kopfmotiv_intervals_and_stays_enumerable() -> None:
    """Finding #0125: the LEAPING (Kopfmotiv) space widens the vocabulary to
    9 moves -- the steps PLUS third/fifth/seventh leaps (+-20, +-30) -- so a
    generated head can carry a distinctive interval. Still exhaustive (9^(N-1))
    and deterministic (A005), and a strict SUPERSET of the stepwise space."""
    leaping = enumerate_heads(notes=5, leaps=True)
    assert len(leaping) == 9 ** 4 and leaping[0].name == "gen5_0000"
    assert {iv for h in leaping for iv in h.intervals_raw} == {-30, -20, -10, -5, 0, 5, 10, 20, 30}
    assert all(h.rhythm == (Fraction(1, 16),) * 5 for h in leaping[:8])
    stepwise_ivsets = {h.intervals_raw for h in enumerate_heads(notes=5)}
    leaping_ivsets = {h.intervals_raw for h in leaping}
    assert stepwise_ivsets < leaping_ivsets, "the leaping space must contain every stepwise head"
    assert len(enumerate_heads(notes=6, leaps=True)) == 9 ** 5
