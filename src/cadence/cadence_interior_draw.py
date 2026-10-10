"""The INTERIOR cadence draw (cadence_redesign.md sec 6.3): the light gesture of a non-final slot -- the stamp, or a
CARRIED genre's family member (#0490), or a close its planner names (an imperfect or a deceptive one, the scarlatti
phrase plan P1). Split from `cadence.cadence_select` (M008), whose final-cadence draw it shares `CadenceDraw` and the
variant cursor with.
"""
from __future__ import annotations

from cadence.cadence_grammar import WeightModel
from cadence.cadence_select import CadenceDraw, _Cursor
from common.constants import CADENCE_SLOT_FINAL, CADENCE_SLOT_PHRASE_ANTECEDENT


# The carried interior gestures, best-known first (#0490). Every member states the same bass
# clausula -- the bass line IS the harmony (#0393), so varying it would vary what the cadence MEANS
# rather than how it is said -- and differs above it in contour, rhythm and note count. A metre
# declares as many of them as it can carry; `templates_for_metre` is what says which.
# 3/8 declares none of the three: its carried closes are the DOWNBEAT ARRIVALS (`arrivo_*`, templates.yaml), whose
# bass is the arrival alone, its approach the span's last bar.
CARRIED_FAMILY: tuple[str, ...] = (
    "comma_corrente", "comma_cantizans", "comma_puntata", "arrivo_salto", "arrivo_tenuto")
# The other carried closes a planner may NAME (the scarlatti phrase plan, scarlatti_phrase_design.md P1: Scarlatti's
# interior closes are 22% imperfect and 5% deceptive): the imperfect arrival lands its soprano on the third, the
# deceptive one its bass on the sixth. Each a family of its own, drawn as the perfect one is; 3/8 declares one of each.
CARRIED_BY_FUNCTION: dict[str, tuple[str, ...]] = {"IAC": ("arrivo_terza",), "DC": ("arrivo_inganno",)}
# The carried HALF closes, where a metre declares them (3/8's half arrivals: the dominant on the downbeat with its
# leading tone -- the stamp's 2 over 5 was "a hollow dominant", blind Bob three pieces of three). A metre declaring
# none draws the stamp, `half_cadence`, as every carried genre always has.
HALF_FAMILY: tuple[str, ...] = ("arrivo_mezzo", "arrivo_mezzo_tenuto")


def _fresh_member(*, family: tuple[str, ...], available: frozenset[str], exclude: frozenset[str],
                  variant: int, recent: tuple[str, ...] = ()) -> str:
    """One gesture of *family* for one interior: a member this piece has not sounded yet; once every member has
    sounded, one other than the family's most RECENT in *recent* (the piece's gestures in order, where its planner
    keeps them: blind Bob on the phrase plan's screen, "the identical formula four bars apart")."""
    offered: list[str] = [name for name in family if name in available]
    assert offered, (
        f"a carried interior needs one of {list(family)} for this metre, but none is "
        f"declared (available={sorted(available)}); add the metre to data/cadences/templates.yaml")
    fresh: list[str] = [name for name in offered if name not in exclude]
    if not fresh:
        last: str | None = next((name for name in reversed(recent) if name in offered), None)
        fresh = [name for name in offered if name != last]
    return (fresh or offered)[variant % len(fresh or offered)]  # lawcheck: L028 a plain index into a list of gesture names, not a musical quantity


def draw_interior(
    *,
    weight_model: WeightModel,
    slot: str,
    available: frozenset[str],
    variant: int,
    carried: bool = False,
    exclude: frozenset[str] = frozenset(),
    function: str | None = None,
    recent: tuple[str, ...] = (),
) -> CadenceDraw:
    """Draw the light interior gesture for a non-final slot (cadence_redesign.md sec 6.3).

    Every interior is `comma`/`light` (the weight table caps it, D017): a
    phrase-antecedent rests open on the dominant (a light half close), every other
    interior is a light authentic breath (the one-bar `comma`, V-I). The ceremonial
    2-bar `doppia`/`composta` are unreachable at any interior slot by construction.

    *carried* draws from the CARRIED FAMILY instead (#0490, operator ruling 2026-09-19 by ear: at
    an interior arrival "the motor should THIN, not HALT"). `comma` puts both voices on the same
    two long notes, which in a running two-part texture is a homophonic block -- the halt the
    ruling refuses. Every carried member keeps the comma's bass clausula note for note, so the
    declared harmonic rhythm is identical (#0393), and lets the SOPRANO run into the arrival.
    Opt-in per genre (`carry_interior_cadence`), so every genre without it is byte-identical. The
    half close is untouched: a phrase-antecedent resting open on the dominant is already not a halt.

    *exclude* is the gestures this piece has already sounded. Blind Bob on the first build, which
    had ONE carried template: "identical rhythm, identical contour, identical bass motion -- the
    second is not a second event, it is the first one again, a fifth up". So the family is drawn
    from without repeating a member while another is fresh -- W2's exhibition law, the same one the
    episode alphabet and the rhythm-transform schedule take. When the metre declares only one
    member, or the piece has spent them all, the excluded one stands again rather than a gesture
    being degraded to avoid it (L021).

    *function* is a close the planner NAMES for a non-antecedent slot (`CARRIED_BY_FUNCTION`: an imperfect or a
    deceptive close; None the perfect one). Only a carried genre names one -- the stamp has no such gesture. A carried
    genre's half close is drawn from `HALF_FAMILY` the same way where its metre declares one; elsewhere it is the
    stamp, as it was. *recent* is the piece's gestures in order, where the planner keeps them (`_fresh_member`); empty, a spent
    family draws as before."""
    assert slot != CADENCE_SLOT_FINAL, "draw_interior called for the final slot"
    assert function is None or (carried and function in CARRIED_BY_FUNCTION
                                and slot != CADENCE_SLOT_PHRASE_ANTECEDENT), (
        f"an interior close named {function!r} at slot {slot!r} (carried={carried}): a planner names only "
        f"{sorted(CARRIED_BY_FUNCTION)} for a carried genre's authentic slot")
    cur: _Cursor = _Cursor(variant)
    weight: str = str(cur.pick(list(weight_model.by_slot[slot])))
    authentic: str = "comma"
    if carried:
        authentic = _fresh_member(family=CARRIED_BY_FUNCTION.get(function or "", CARRIED_FAMILY), available=available,
                                  exclude=exclude, variant=variant, recent=recent)
    template: str = authentic
    if slot == CADENCE_SLOT_PHRASE_ANTECEDENT:
        carried_half: bool = carried and any(name in available for name in HALF_FAMILY)
        template = _fresh_member(family=HALF_FAMILY, available=available, exclude=exclude, variant=variant,
                                 recent=recent) if carried_half else "half_cadence"
    ctype: str = "HC" if slot == CADENCE_SLOT_PHRASE_ANTECEDENT else function or "PAC"
    assert template in available, (
        f"the interior {slot!r} needs the {template!r} template for this metre, but it "
        f"is absent (available={sorted(available)}); add the metre to data/cadences/templates.yaml"
    )
    return CadenceDraw(ctype, template, weight, None, None, None, False)
