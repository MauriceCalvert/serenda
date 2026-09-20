"""The interior arrival THINS the motor instead of halting it (#0490).

Operator ruling 2026-09-19, by ear, on a render of invention C/1000: "the arrival is right but a
bar of 4 attacks is too much of a stop -- the motor should THIN, not HALT." The `comma` stamp puts
BOTH voices on the same two long notes, which mid-flow is a homophonic block. `comma_corrente`
keeps the comma's bass clausula note for note and lets the soprano run into the arrival.
"""
from fractions import Fraction


from cadence.cadence_select import draw_interior
from cadence.cadence_renderer import load_cadence_template
from cadence.cadence_template import bass_harmonic_rhythm
from common.constants import CADENCE_WEIGHT_PATH
from common.constants_root import _ROOT
from cadence.cadence_grammar import load_weight_model
from cadence.cadence_select import _CARRIED_FAMILY
from planner.cadence_planner_octaves import _DESCENT_TEMPLATES
from common.constants import CADENCE_BROADENING_DURATIONS
from theory.sg_constants import VALID_DURATIONS

_TEMPLATES = _ROOT / "data" / "cadences" / "templates.yaml"
_METRES: tuple[tuple[int, int], ...] = ((3, 4), (4, 4), (3, 2))
_SLOT: str = "span-end"


def _both(metre: tuple[int, int]):
    return (load_cadence_template(templates_path=_TEMPLATES, name="comma", metre=metre),
            load_cadence_template(templates_path=_TEMPLATES, name="comma_corrente", metre=metre))


def _family(metre: tuple[int, int]) -> dict:
    """Every carried member this metre declares, by name."""
    out: dict = {}
    for name in _CARRIED_FAMILY:
        try:  # lawcheck: L001 load_cadence_template signals an undeclared metre by raising
            out[name] = load_cadence_template(
                templates_path=_TEMPLATES, name=name, metre=metre)
        except (AssertionError, KeyError):
            continue
    return out


def check_every_carried_member_declares_the_stamps_HARMONY() -> None:
    """#0393: the BASS line IS the cadence's harmonic rhythm, so a running bass would fabricate a
    chord per note, and varying it between members would vary what the cadence MEANS rather than
    how it is said. The contract is the DEGREES and the onsets at which the bass moves --
    `bass_harmonic_rhythm` itself -- not the last note's length, which the release shortens."""
    for metre in _METRES:
        comma, _ = _both(metre)
        expected = bass_harmonic_rhythm(template=comma)
        for name, t in _family(metre).items():
            assert t.bass.degrees == comma.bass.degrees, f"{name} {metre}"
            assert bass_harmonic_rhythm(template=t) == expected, f"{name} {metre}"


def check_the_family_members_are_audibly_DIFFERENT_gestures() -> None:
    """The must-reject, and the whole point of the family: blind Bob on the one-template build --
    "identical rhythm, identical contour, identical bass motion; the second is not a second event,
    it is the first one again, a fifth up". Two members sharing BOTH degrees and durations would
    reinstate exactly that."""
    for metre in _METRES:
        shapes = {
            name: (tuple(t.soprano.degrees), tuple(t.soprano.durations))
            for name, t in _family(metre).items()
        }
        assert len(set(shapes.values())) == len(shapes), f"{metre}: duplicate gesture in {shapes}"


def check_every_carried_member_lands_on_the_tonic_and_can_be_suspended() -> None:
    """A member that does not land on 1 is not an authentic arrival; a soprano note under 1/8
    halves to 1/32, outside `theory.sg_constants.VALID_DURATIONS`, so the whole template becomes
    unsuspendable (the fixture the first 3/4 build FAILED)."""
    for metre in _METRES:
        for name, t in _family(metre).items():
            assert t.soprano.degrees[-1] == 1, f"{name} {metre} lands on {t.soprano.degrees[-1]}"
            for dur in t.soprano.durations:
                assert dur / 2 in VALID_DURATIONS, f"{name} {metre}: {dur} cannot be suspended"


def check_a_carried_draw_does_not_repeat_a_gesture_while_one_is_fresh() -> None:
    """The exhibition law over the cadence family: a piece's second interior arrival takes a
    member the first did not. Falsifiable against the one-template build, where both arrivals
    were the same object."""
    model = load_weight_model(CADENCE_WEIGHT_PATH)
    available = frozenset({"comma", "half_cadence", *_CARRIED_FAMILY})
    first = draw_interior(
        weight_model=model, slot=_SLOT, available=available, variant=0, carried=True)
    second = draw_interior(
        weight_model=model, slot=_SLOT, available=available, variant=0, carried=True,
        exclude=frozenset({first.template}))
    assert second.template != first.template
    assert second.template in _CARRIED_FAMILY


def check_a_spent_family_repeats_rather_than_degrading() -> None:
    """L021: with every member spent the draw stands on one again -- it never falls back to the
    stamp, which is the halt the whole finding exists to remove."""
    model = load_weight_model(CADENCE_WEIGHT_PATH)
    available = frozenset({"comma", "half_cadence", *_CARRIED_FAMILY})
    drawn = draw_interior(
        weight_model=model, slot=_SLOT, available=available, variant=0, carried=True,
        exclude=frozenset(_CARRIED_FAMILY))
    assert drawn.template in _CARRIED_FAMILY, drawn.template


def check_the_soprano_moves_where_the_stamps_did_not() -> None:
    """The must-reject: if the soprano stops matching the stamp's two long notes this test is
    measuring nothing. The comma's soprano is two notes; the carried one runs."""
    for metre in _METRES:
        comma, corrente = _both(metre)
        assert len(comma.soprano.degrees) == 2, metre
        assert len(corrente.soprano.degrees) > len(comma.soprano.degrees), metre


def check_the_approach_descends_stepwise_to_the_tonic() -> None:
    """One gesture, not a scatter: consecutive falling degrees landing on 1."""
    for metre in _METRES:
        _, corrente = _both(metre)
        degrees = list(corrente.soprano.degrees)
        assert degrees[-1] == 1, f"{metre}: lands on {degrees[-1]}, not the tonic"
        assert degrees == sorted(degrees, reverse=True), f"{metre}: {degrees} is not a descent"
        assert all(a - b == 1 for a, b in zip(degrees, degrees[1:])), f"{metre}: {degrees} skips"


def check_no_approach_note_is_too_short_to_carry_a_suspension() -> None:
    """The fixture the first build FAILED: a 1/16 approach halves to 1/32, which is outside
    `theory.sg_constants.VALID_DURATIONS`, so `cadence_voice_geometry` refuses to suspend it and
    every template carrying one is unsuspendable. The approach fills the DOMINANT's span in
    quavers for exactly this reason."""
    for metre in _METRES:
        _, corrente = _both(metre)
        for dur in corrente.soprano.durations:
            assert dur / 2 in VALID_DURATIONS, f"{metre}: {dur} cannot be suspended"


def check_the_approach_fills_the_dominant_span_and_the_tonic_holds_the_rest() -> None:
    """The rule across the metres: the moving notes occupy exactly the bass's first (dominant)
    note, and the tonic holds for the remainder."""
    for metre in _METRES:
        _, corrente = _both(metre)
        dominant_span: Fraction = corrente.bass.durations[0]
        approach: Fraction = sum(corrente.soprano.durations[:-1], Fraction(0))
        assert approach == dominant_span, f"{metre}: approach {approach} vs V {dominant_span}"
        assert corrente.soprano.durations[-1] == corrente.bass.durations[-1], metre


def check_carried_is_opt_in_so_every_other_genre_is_byte_identical() -> None:
    """The default must still draw the stamp: a genre that does not opt in cannot change."""
    model = load_weight_model(CADENCE_WEIGHT_PATH)
    available = frozenset({"comma", "comma_corrente", "half_cadence"})
    plain = draw_interior(weight_model=model, slot=_SLOT, available=available, variant=0)
    carried = draw_interior(
        weight_model=model, slot=_SLOT, available=available, variant=0, carried=True)
    assert plain.template == "comma"
    assert carried.template == "comma_corrente"
    assert (plain.cadence_type, plain.weight) == (carried.cadence_type, carried.weight), (
        "carrying the arrival must change the GESTURE only, never its type or weight")


def check_the_descent_seating_covers_the_carried_comma() -> None:
    """A long descending cadence line folds up an octave when `assign_octaves` prefers an
    in-register octave over the line's contour -- the apex cut-off already fixed for the grand
    final descent. invention C/1000 bar 20 seated D5-C5-B4-A5-G5 before this."""
    assert "comma_corrente" in _DESCENT_TEMPLATES


def check_every_carried_member_ENDS_SHORT_so_both_voices_breathe() -> None:
    """The RELEASE (#0490). Blind Bob on the build without it, twice: "the minim is cut off by
    the barline and the semiquavers resume instantly, so the ear gets a pause in the attack rate
    but never a release". Both voices must give the tail of the bar back TOGETHER -- a pause in
    one voice is not silence. Falsifiable against every earlier build, in which
    `cadence_template` demanded the durations sum to the bar exactly."""
    for metre in _METRES:
        bar: Fraction = Fraction(metre[0], metre[1])
        for name, t in _family(metre).items():
            sop: Fraction = sum(t.soprano.durations, Fraction(0))
            bass: Fraction = sum(t.bass.durations, Fraction(0))
            assert sop == bass, f"{name} {metre}: voices stop apart ({sop} vs {bass})"
            assert sop < bar, f"{name} {metre}: fills the bar, so there is no release"


def check_the_release_is_a_legal_rest_value() -> None:
    """A template that ends short must give back a duration the notation has, or a mistyped
    close would silently shorten instead of failing."""
    for metre in _METRES:
        bar: Fraction = Fraction(metre[0], metre[1])
        for name, t in _family(metre).items():
            release: Fraction = bar - sum(t.soprano.durations, Fraction(0))
            assert (release in VALID_DURATIONS
                    or release in CADENCE_BROADENING_DURATIONS), f"{name} {metre}: {release}"


def check_the_stamp_still_fills_its_bar() -> None:
    """The must-NOT-change: `comma` is what a homophonic genre's medial draws, and a phrase end
    there SHOULD halt. Only the carried family breathes."""
    for metre in _METRES:
        comma, _ = _both(metre)
        assert sum(comma.soprano.durations, Fraction(0)) == Fraction(metre[0], metre[1]), metre
        assert sum(comma.bass.durations, Fraction(0)) == Fraction(metre[0], metre[1]), metre
