"""The interior arrival THINS the motor instead of halting it (#0490).

Operator ruling 2026-09-19, by ear, on a render of invention C/1000: "the arrival is right but a
bar of 4 attacks is too much of a stop -- the motor should THIN, not HALT." The `comma` stamp puts
BOTH voices on the same two long notes, which mid-flow is a homophonic block. `comma_corrente`
keeps the comma's bass clausula note for note and lets the soprano run into the arrival.
"""
from fractions import Fraction

import yaml

from cadence.cadence_select import draw_interior
from cadence.cadence_renderer import load_cadence_template
from cadence.cadence_template import bass_harmonic_rhythm
from common.constants import CADENCE_WEIGHT_PATH
from common.constants_root import _ROOT
from cadence.cadence_grammar import load_weight_model
from cadence.cadence_select import CARRIED_FAMILY
from planner.cadence_planner_octaves import seat_formula
from planner.entry_planner import _degree_octave_midi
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
    for name in CARRIED_FAMILY:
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
    available = frozenset({"comma", "half_cadence", *CARRIED_FAMILY})
    first = draw_interior(
        weight_model=model, slot=_SLOT, available=available, variant=0, carried=True)
    second = draw_interior(
        weight_model=model, slot=_SLOT, available=available, variant=0, carried=True,
        exclude=frozenset({first.template}))
    assert second.template != first.template
    assert second.template in CARRIED_FAMILY


def check_a_spent_family_repeats_rather_than_degrading() -> None:
    """L021: with every member spent the draw stands on one again -- it never falls back to the
    stamp, which is the halt the whole finding exists to remove."""
    model = load_weight_model(CADENCE_WEIGHT_PATH)
    available = frozenset({"comma", "half_cadence", *CARRIED_FAMILY})
    drawn = draw_interior(
        weight_model=model, slot=_SLOT, available=available, variant=0, carried=True,
        exclude=frozenset(CARRIED_FAMILY))
    assert drawn.template in CARRIED_FAMILY, drawn.template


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


def _seated_pitches(name: str, degrees: tuple[int, ...], key: str,
                    register: tuple[int, int]) -> list[int]:
    """The MIDI line a soprano formula is seated as, on a keyboard band."""
    octaves = seat_formula(degrees=degrees, name=name, key=key, register=register,
                           band=(53, 84))
    return [_degree_octave_midi(degree=d, octave=o, key=key) for d, o in zip(degrees, octaves)]


def check_a_formula_is_seated_as_one_line_where_the_band_cuts_it() -> None:
    """MUST-REJECT the note-by-note seat: invention C/1018 bar 24 sounded comma_cantizans as
    A#4 A5 G5 E5 F5 -- the arc band (73, 80) cut the 4-3-2-7-1 line, and the per-note walk moved
    A4 up an octave, a seventh leap off an unprepared dissonance. Seated whole it is
    A#5 A5 G5 E5 F5: the whole-line octave with the least spill, every move a step or a third."""
    t = load_cadence_template(templates_path=_TEMPLATES, name="comma_cantizans", metre=(4, 4))
    assert _seated_pitches("comma_cantizans", t.soprano.degrees, "F", (73, 80)) == [
        82, 81, 79, 76, 77]


def check_every_soprano_formula_keeps_its_steps_in_every_band() -> None:
    """Every template's soprano, in every metre it declares, seated against a narrow band slid
    across the keyboard (7 semitones, the arc's band one bar off its climax), never sounds a move
    wider than a third: a formula moves by step or third, and its seat may not fold one into a
    sixth or seventh (9 of 13 interior comma_cantizans and 6 of 13 comma_puntata did, measured
    over four genres on master ba4d788e6)."""
    data = yaml.safe_load(_TEMPLATES.read_text(encoding="utf-8"))
    for name, metres in data.items():
        for metre_text, body in metres.items():
            degrees = tuple(body["soprano"]["degrees"])
            for lo in range(60, 80):
                line = _seated_pitches(name, degrees, "C", (lo, lo + 7))
                moves = [abs(b - a) for a, b in zip(line, line[1:])]
                assert all(m <= 4 for m in moves), (name, metre_text, lo, line)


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
