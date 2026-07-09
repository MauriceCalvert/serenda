"""Guard for the per-form prelude recipe loader (forms_load / forms_parse / forms.yaml).

The prelude's front door -- engine, register, the major/minor grand tours,
the per-leg texture map -- moved from Python constants to DATA (A003,
prelude_refactor_plan.md Phase 1a.3). Two things must hold: the shipped
``grand`` form reproduces the old constants EXACTLY (the byte-identity proof
of the migration), and the loader is a FALSIFIABLE validator -- every
malformed recipe throws at source (the no-fallback law; a validator that has
never rejected proves nothing).
"""

from fractions import Fraction

import pytest

from figuration.fortspinnung.forms_load import load_form
from figuration.fortspinnung.forms_parse import (
    parse_figure,
    parse_form,
    parse_station,
    parse_texture,
)
from figuration.fortspinnung.slot_figure import CLASSIC, StepFigure
from figuration.fortspinnung.textures import LegTexture

# The pre-migration full_prelude.py constants -- the fixture the ``grand`` form
# must reproduce byte-for-byte (the recipe that ships every audition today).
_SHIPPED_MAJOR_TOUR: tuple[tuple[int, str], ...] = ((6, "minor"), (2, "minor"), (5, "major"))
_SHIPPED_MINOR_TOUR: tuple[tuple[int, str], ...] = ((3, "major"), (4, "minor"), (5, "minor"))
_SHIPPED_TEXTURES: tuple[LegTexture, ...] = (
    LegTexture(intensity="held", chords_per_lead=4),
    LegTexture(intensity="ornament", suspend=True),
    LegTexture(intensity="sparse", chords_per_lead=3),
    LegTexture(intensity="walking"),
    LegTexture(intensity="pulse", settle_to="held", solo_tail=1),
)


def check_grand_form_reproduces_the_shipped_constants() -> None:
    """The ``grand`` form is byte-for-byte the pre-migration recipe: same
    engine, register, both tours, and every LegTexture field. This is the
    migration's proof -- if the YAML drifts from the constants, the full
    prelude changes, and this fails."""
    form = load_form("grand")
    assert form.engine == "descending_fifths" and form.register == "low", (
        f"grand form engine/register drifted: {form.engine!r}/{form.register!r}"
    )
    assert form.major_tour == _SHIPPED_MAJOR_TOUR, form.major_tour
    assert form.minor_tour == _SHIPPED_MINOR_TOUR, form.minor_tour
    assert form.textures == _SHIPPED_TEXTURES, form.textures
    # No per-leg engine override in the shipped recipe: every leg rides the wheel.
    assert form.leg_engines == ("descending_fifths",) * len(form.textures), form.leg_engines
    # The shipped default renders the head under a SINGLE rider -- the classic
    # surface -- so the head-gate reduces to the stepwise gate, byte-identical
    # (the leaping head is opt-in via a form whose legs ride the slot rider, #0125).
    assert form.head_riders() == (CLASSIC,), form.head_riders()


def _grand_raw() -> dict:
    """A minimal WELL-FORMED raw form (the shipped recipe as a mapping) -- the
    baseline each rejecting fixture mutates one field of."""
    return {
        "register": "low",
        "engine": "descending_fifths",
        "major_tour": [[6, "minor"], [2, "minor"], [5, "major"]],
        "minor_tour": [[3, "major"], [4, "minor"], [5, "minor"]],
        "textures": [
            {"intensity": "held", "chords_per_lead": 4},
            {"intensity": "ornament", "suspend": True},
            {"intensity": "sparse", "chords_per_lead": 3},
            {"intensity": "walking"},
            {"intensity": "pulse", "settle_to": "held", "solo_tail": 1},
        ],
    }


def check_the_baseline_raw_form_parses() -> None:
    """Sanity: the un-mutated baseline is accepted (so each rejection below is
    caused by the mutation, not a broken baseline)."""
    form = parse_form("baseline", _grand_raw())
    assert form.textures == _SHIPPED_TEXTURES


def check_form_rejects_malformed_recipes() -> None:
    """FALSIFIABLE: each fixture mutates one field of the well-formed baseline
    into an error the loader must reject at source. A silently-accepted typo is
    a no-fallback violation."""
    def mutate(**changes: object) -> dict:
        raw = _grand_raw()
        raw.update(changes)
        return raw

    rejects: list[dict] = [
        mutate(engine="no_such_engine"),                 # undefined engine
        mutate(register="no_such_register"),             # undefined register
        {**_grand_raw(), "extra": 1},                    # unknown top-level key
        {k: v for k, v in _grand_raw().items() if k != "engine"},   # missing key
        mutate(major_tour=[[6, "minor"], [2, "minor"]]),  # tour lengths differ
        mutate(major_tour=[[6, "minor"], [2, "minor"], [5, "major"], [4, "minor"]],
               minor_tour=[[3, "major"], [4, "minor"], [5, "minor"], [1, "major"]]),  # texture count wrong
        mutate(textures=[{"intensity": "held"}] * 5 + [{"intensity": "held"}]),  # too many textures
    ]
    for raw in rejects:
        with pytest.raises(AssertionError):
            parse_form("bad", raw)


def check_texture_and_station_and_figure_reject_bad_data() -> None:
    """FALSIFIABLE at the leaf parsers: a bad station, a bad texture key, a
    non-bool suspend, and a bad figure grain each throw."""
    with pytest.raises(AssertionError):
        parse_station("bad", [8, "minor"])            # degree out of 1-7
    with pytest.raises(AssertionError):
        parse_station("bad", [5, "dorian"])           # unknown mode
    with pytest.raises(AssertionError):
        parse_texture("bad", {"intensity": "held", "nope": 1})   # unknown texture key
    with pytest.raises(AssertionError):
        parse_texture("bad", {"intensity": "held", "suspend": "yes"})  # non-bool suspend
    with pytest.raises(AssertionError):
        parse_texture("bad", {"intensity": "held", "engine": "no_such_engine"})  # bad leg engine
    with pytest.raises(AssertionError):
        parse_figure("bad", {"grain": "1/32"})        # unsupported grain
    with pytest.raises(AssertionError):
        parse_figure("bad", {"slots": "true"})        # non-bool slots


def check_a_figure_texture_round_trips() -> None:
    """A texture carrying a slot figure parses to the matching StepFigure (the
    magnitude-rider seam is data-reachable, Phase 2 knob ii)."""
    tx, engine = parse_texture("f", {"intensity": "held",
                                     "figure": {"slots": True, "notes": 5, "grain": "1/16"}})
    assert engine is None
    assert tx.figure == StepFigure(grain=Fraction(1, 16), notes=5, slots=True)
    assert tx.figure != CLASSIC


def check_head_riders_are_derived_from_the_legs() -> None:
    """The gate rider set is DERIVED from what the legs render (finding #0125),
    not declared: a dialogue leg contributes the classic surface, a static leg
    its own (slots, gain) figure, de-duplicated. So an all-classic form yields
    just CLASSIC (the byte-identical stepwise gate), an all-slot form just the
    slot rider, and a MIXED form BOTH -- the reason its head must sing under the
    slot rider yet still move under the classic one."""
    raw = _grand_raw()   # all-classic (dialogue + classic static legs)
    assert parse_form("classic", raw).head_riders() == (CLASSIC,)
    raw["textures"] = [
        {"intensity": "walking", "figure": {"slots": True, "gain": 2}},
        {"intensity": "held", "chords_per_lead": 4},
        {"intensity": "sparse", "chords_per_lead": 3},
        {"intensity": "ornament", "suspend": True, "figure": {"slots": True, "gain": 2}},
        {"intensity": "pulse", "settle_to": "held", "solo_tail": 1, "figure": {"slots": True, "gain": 2}},
    ]
    mixed = parse_form("mixed", raw).head_riders()
    assert set(mixed) == {CLASSIC, StepFigure(slots=True, gain=2)}, mixed
    all_slot = [{"intensity": "held", "figure": {"slots": True, "gain": 2}}] * 4 + [
        {"intensity": "pulse", "settle_to": "held", "solo_tail": 1, "figure": {"slots": True, "gain": 2}}]
    assert parse_form("allslot", {**_grand_raw(), "textures": all_slot}).head_riders() == (
        StepFigure(slots=True, gain=2),)


def check_pedal_field_is_optional_and_guarded() -> None:
    """The doorstep dominant-pedal length is optional form data (the 846 climax
    build, fix A/D): ``grand`` omits it (None), a form may set it, and a
    non-positive pedal throws at source."""
    assert load_form("grand").pedal is None
    assert load_form("evolved").pedal == 8
    with pytest.raises(AssertionError, match="pedal"):
        parse_form("bad", {**_grand_raw(), "pedal": 0})


def check_kopfmotiv_and_vordersatz_fields() -> None:
    """The Kopfmotiv length and the Vordersatz engine are optional form data
    (2026-07-08): the shipped ``grand`` omits both (head 5, no fore-statement --
    byte-identical), the live ``concert`` sets a 6-note head and the ``vordersatz``
    engine, and each is a FALSIFIABLE parse: a sub-2 head, a non-int head, an
    undefined vordersatz engine, and a SPINNING vordersatz engine (it must be
    cadential -- it states home, it does not spin) all throw at source."""
    grand = load_form("grand")
    assert grand.kopfmotiv_notes == 5 and grand.vordersatz is None, (
        f"grand must keep the shipped defaults, got "
        f"{grand.kopfmotiv_notes}/{grand.vordersatz!r}"
    )
    concert = load_form("concert")
    assert concert.kopfmotiv_notes == 6 and concert.vordersatz == "vordersatz", (
        f"concert must carry the 6-note head + vordersatz, got "
        f"{concert.kopfmotiv_notes}/{concert.vordersatz!r}"
    )
    assert concert.vordersatz_fill == "triad" and load_form("grand").vordersatz_fill == "none", (
        f"concert fills the triad, grand does not: "
        f"{concert.vordersatz_fill!r}/{load_form('grand').vordersatz_fill!r}"
    )
    with pytest.raises(AssertionError, match="kopfmotiv_notes"):
        parse_form("bad", {**_grand_raw(), "kopfmotiv_notes": 1})       # a head needs a move
    with pytest.raises(AssertionError, match="kopfmotiv_notes"):
        parse_form("bad", {**_grand_raw(), "kopfmotiv_notes": "6"})     # non-int
    with pytest.raises(AssertionError):
        parse_form("bad", {**_grand_raw(), "vordersatz": "no_such_engine"})  # undefined
    with pytest.raises(AssertionError, match="cadential"):
        parse_form("bad", {**_grand_raw(), "vordersatz": "descending_fifths"})  # spinning
    with pytest.raises(AssertionError, match="vordersatz_fill"):
        parse_form("bad", {**_grand_raw(), "vordersatz_fill": "quad"})  # not a fill level
