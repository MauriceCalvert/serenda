"""The interior arrival THINS the motor instead of halting it (#0490).

Operator ruling 2026-09-19, by ear, on a render of invention C/1000: "the arrival is right but a
bar of 4 attacks is too much of a stop -- the motor should THIN, not HALT." The `comma` stamp puts
BOTH voices on the same two long notes, which mid-flow is a homophonic block. `comma_corrente`
keeps the comma's bass clausula note for note and lets the soprano run into the arrival.
"""
from fractions import Fraction

import pytest
import yaml

from cadence.cadence_interior_draw import draw_interior
from cadence.cadence_renderer import load_cadence_template
from cadence.cadence_template import bass_harmonic_rhythm
from common.constants import CADENCE_WEIGHT_PATH
from common.constants_root import _ROOT
from cadence.cadence_grammar import load_weight_model
from cadence.cadence_interior_draw import CARRIED_FAMILY
from planner.cadence_planner_octaves import seat_formula
from planner.entry_planner import _degree_octave_midi
from common.constants import CADENCE_BROADENING_DURATIONS
from theory.sg_constants import VALID_DURATIONS

_TEMPLATES = _ROOT / "data" / "cadences" / "templates.yaml"
# The metres whose carried closes run INTO the arrival over the comma's bass. 3/8's are DOWNBEAT ARRIVALS instead
# (templates.yaml `arrivo_*`), held to their own contract below.
_METRES: tuple[tuple[int, int], ...] = ((3, 4), (4, 4), (3, 2))
_QUAVER_METRES: tuple[tuple[int, int], ...] = _METRES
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
    for metre in _QUAVER_METRES:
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
    for metre in _QUAVER_METRES:
        _, corrente = _both(metre)
        for dur in corrente.soprano.durations:
            assert dur / 2 in VALID_DURATIONS, f"{metre}: {dur} cannot be suspended"


def check_an_interior_gesture_is_never_suspended() -> None:
    """What lets 3/8's semiquaver approach stand: every interior weight declares no suspension, so no carried member
    is ever split. Must reject a weight table that lets an interior suspend."""
    model = load_weight_model(CADENCE_WEIGHT_PATH)
    for weight in ("comma", "light"):
        assert not model.gesture[weight].suspension, weight


def check_the_approach_fills_the_dominant_span_and_the_tonic_holds_the_rest() -> None:
    """The rule across the metres: the moving notes occupy exactly the bass's first (dominant)
    note, and the tonic holds for the remainder."""
    for metre in _METRES:
        for name, t in _family(metre).items():
            dominant_span: Fraction = t.bass.durations[0]
            approach: Fraction = sum(t.soprano.durations[:-1], Fraction(0))
            assert approach == dominant_span, f"{name} {metre}: approach {approach} vs V {dominant_span}"
            assert t.soprano.durations[-1] == t.bass.durations[-1], (name, metre)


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


def _seated_pitches(name: str, degrees: tuple[int, ...], key: str, departure: int) -> list[int]:
    """The MIDI line a soprano formula is seated as from *departure*."""
    octaves = seat_formula(degrees=degrees, name=name, key=key, departure_octave=departure)
    return [_degree_octave_midi(degree=d, octave=o, key=key) for d, o in zip(degrees, octaves)]


def check_a_formula_keeps_its_shape_from_its_departure() -> None:
    """MUST-REJECT the note-by-note seat: invention C/1018 bar 24 departed comma_cantizans on
    A#4 and then carried on in-band first -- A5 G5 E5 F5, a seventh leap off an unprepared
    dissonance. From the same departure the formula keeps its steps: A#4 A4 G4 E4 F4."""
    t = load_cadence_template(templates_path=_TEMPLATES, name="comma_cantizans", metre=(4, 4))
    assert _seated_pitches("comma_cantizans", t.soprano.degrees, "F", 4) == [70, 69, 67, 64, 65]


def check_every_soprano_formula_keeps_its_steps_from_any_departure() -> None:
    """Every template's soprano, in every metre it declares, from every departure octave a
    keyboard cadence uses, sounds its first note in that octave and no move wider than a third:
    the formula moves by step or third and its seat may not fold one into a sixth or seventh
    (9 of 13 interior comma_cantizans and 6 of 13 comma_puntata did, measured over four genres
    on master ba4d788e6)."""
    data = yaml.safe_load(_TEMPLATES.read_text(encoding="utf-8"))
    for name, metres in data.items():
        for metre_text, body in metres.items():
            degrees = tuple(body["soprano"]["degrees"])
            for departure in (3, 4, 5):
                line = _seated_pitches(name, degrees, "C", departure)
                first = _degree_octave_midi(degree=degrees[0], octave=departure, key="C")
                moves = [abs(b - a) for a, b in zip(line, line[1:])]
                assert line[0] == first, (name, metre_text, departure, line)
                assert all(m <= 4 for m in moves), (name, metre_text, departure, line)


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


_ARRIVALS: tuple[tuple[str, int, int], ...] = (   # (name, the arrival's bass degree, the degree the soprano lands on)
    ("arrivo_salto", 1, 1), ("arrivo_tenuto", 1, 1), ("arrivo_terza", 1, 3), ("arrivo_inganno", 6, 1),
    ("arrivo_mezzo", 5, 1), ("arrivo_mezzo_tenuto", 5, 2))


@pytest.mark.parametrize(("name", "bass", "lands"), _ARRIVALS)
def check_a_3_8_arrival_lands_rooted_on_the_downbeat_and_moves_on(name: str, bass: int, lands: int) -> None:
    """The 3/8 carried closes as Scarlatti's own interior cadence bars sound (tools/research/scarlatti_cadence_bars.py): the
    bass is ONE degree, the arrival's root, struck on the downbeat and HELD through the bar; the soprano lands on its
    named degree there and keeps going to the bar's end -- he stops the right hand before the barline 0-2% of the
    time. Must reject the first build's arrivals, which flicked up a third or fifth and fell silent on the last
    quaver ("they all have unusual cadences", the operator 2026-10-11), and a stamp whose bass moves (V-I in the bar).
    Every soprano note is a tone of the arrival's chord but a passing one between two chord tones or an appoggiatura
    falling by step onto one (the half close's 4-3)."""
    t = load_cadence_template(templates_path=_TEMPLATES, name=name, metre=(3, 8))
    bar = Fraction(3, 8)
    assert tuple(t.bass.degrees) == (bass,) and t.soprano.degrees[0] == lands
    assert sum(t.soprano.durations, Fraction(0)) == sum(t.bass.durations, Fraction(0)) == bar, (
        f"{name}: both hands fill the bar -- no release")
    chord = {(bass - 1 + step) % 7 + 1 for step in (0, 2, 4)}
    degrees = list(t.soprano.degrees)
    for k, d in enumerate(degrees):
        passing = 0 < k < len(degrees) - 1 and abs(degrees[k - 1] - d) == abs(degrees[k + 1] - d) == 1
        leaning = k + 1 < len(degrees) and degrees[k + 1] in chord and (d - degrees[k + 1]) % 7 == 1
        assert d in chord or passing or leaning, (name, degrees, chord)


def check_a_3_8_arrival_plans_its_one_harmony() -> None:
    """The grid of a downbeat arrival is the arrival alone -- I, vi or V -- from the bar's start: its approach is the
    span's last bar. Must reject the comma's two-harmony plan on a one-degree bass."""
    from planner.harmonic_planner_cadence import _cadence_bar_protos
    from common.domain import CadenceSpec
    for name, ctype, slot, root in (("arrivo_salto", "PAC", "span-end", 1), ("arrivo_inganno", "DC", "span-end", 6),
                                    ("arrivo_mezzo", "HC", "phrase-antecedent", 5)):
        spec = CadenceSpec(bar=1, cadence_type=ctype, local_key="C", suspension=None, bars=1, octaves={},
                           template=name, slot=slot)
        protos = _cadence_bar_protos(bar=1, cadence=spec, metre=(3, 8))
        assert [(p.root_degree, p.start) for p in protos] == [(root, Fraction(0))], name


def check_a_named_close_is_drawn_with_its_type() -> None:
    """A carried genre naming an imperfect or a deceptive close gets its gesture and its type; must reject naming one
    for a genre that does not carry, which has no such gesture."""
    model = load_weight_model(CADENCE_WEIGHT_PATH)
    available = frozenset({"comma", "arrivo_salto", "arrivo_terza", "arrivo_inganno", "half_cadence", "arrivo_mezzo"})
    iac = draw_interior(weight_model=model, slot=_SLOT, available=available, variant=0, carried=True, function="IAC")
    dc = draw_interior(weight_model=model, slot=_SLOT, available=available, variant=0, carried=True, function="DC")
    hc = draw_interior(weight_model=model, slot="phrase-antecedent", available=available, variant=0, carried=True)
    assert [(d.cadence_type, d.template) for d in (iac, dc, hc)] == [
        ("IAC", "arrivo_terza"), ("DC", "arrivo_inganno"), ("HC", "arrivo_mezzo")]
    with pytest.raises(AssertionError, match="names only"):
        draw_interior(weight_model=model, slot=_SLOT, available=available, variant=0, function="IAC")


def check_a_spent_family_does_not_repeat_its_last_gesture() -> None:
    """Blind Bob on the phrase plan's screen: "the identical formula four bars apart". Once every member has sounded,
    the draw avoids the most RECENT one, whatever the variant."""
    model = load_weight_model(CADENCE_WEIGHT_PATH)
    available = frozenset({"comma", "comma_corrente", "comma_cantizans", "half_cadence"})
    spent = frozenset({"comma_corrente", "comma_cantizans"})
    for variant in range(6):
        for last, other in (("comma_corrente", "comma_cantizans"), ("comma_cantizans", "comma_corrente")):
            draw = draw_interior(weight_model=model, slot=_SLOT, available=available, variant=variant, carried=True,
                                 exclude=spent, recent=("comma_corrente", "comma_cantizans", "half_cadence", last))
            assert draw.template == other, (variant, last, draw.template)

