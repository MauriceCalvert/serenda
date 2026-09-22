"""L010 as amended 2026-09-22 (#0411): a MINOR key area's dominant carries its
leading tone whether or not it resolves down a fifth.

The struck clause was *"a sequence-interior minor v that resolves nowhere is not a
functioning dominant and stays natural"*. Bach's 15 Sinfonias refute it: a minor key
area of >= 3 bars sounds its own leading tone in 33 of 36 cases (91.7%) against our 0%,
and the raise is a property of the station's INTERIOR (91.7%) rather than of its
boundary (6.1%) -- which is exactly the population the clause forbade. It is a CONSTANT
and not a draw: the successor chord, the position in the key area and the metric
position all fail as discriminators, and "always raise" beat every conditional tested
(95/126 against 93/126).

So this file is written around the REJECTIONS as much as the acceptances. The rule must
upgrade every degree-5 slot in a minor local key and NOTHING else it did not already
upgrade -- in particular not the minor subtonic VII (also D-function), not a tonic or
predominant, and not, as a successor condition, the deceptive V -> VI, which was measured
at 58% and is outside the ruling.
"""
from fractions import Fraction

from common.domain import HarmonicSlot
from planner.harmonic_planner_proto import Proto
from planner.harmonic_planner_resolve import resolve_protos

# D minor: natural scale D E F G A A#/Bb C. Degree 5 is A; its natural triad is
# A-C-E (minor, pcs 9/0/4) and its TRUE dominant is A-C#-E (major, pcs 9/1/4),
# raising the natural C.
_DM_V_NATURAL: frozenset[int] = frozenset({9, 0, 4})
_DM_V_DOMINANT: frozenset[int] = frozenset({9, 1, 4})
_DM_RAISED_C: frozenset[int] = frozenset({0})


def _proto(*, bar: int, key: str, degree: int) -> Proto:
    """A plain sequence-interior proto: nothing pre-flagged, so the resolve pass's
    own decision is the only thing under test."""
    return Proto(
        start=Fraction(bar - 1), end=Fraction(bar), local_key=key,
        root_degree=degree, force_dominant=False, secondary_target=None,
        numeral_override=None, is_dominant_prep=False,
    )


def _resolve(*, key: str, degrees: list[int]) -> list[HarmonicSlot]:
    return resolve_protos(protos=[_proto(bar=i + 1, key=key, degree=d)
                                  for i, d in enumerate(degrees)])


# ---------------------------------------------------------------------------
# The amendment: minor degree 5 upgrades on every successor, and on none
# ---------------------------------------------------------------------------


def check_minor_v_upgrades_into_a_deceptive_sixth() -> None:
    """v -> VI. The ruling's own named non-case for a CONDITIONAL rule is an ordinary
    case for the constant: it is not the successor that warrants the raise."""
    slot: HarmonicSlot = _resolve(key="Dm", degrees=[5, 6])[0]
    assert slot.numeral == "V", f"minor v -> VI must upgrade, got {slot.numeral!r}"
    assert slot.chord_pcs == _DM_V_DOMINANT, slot.chord_pcs
    assert slot.raised_natural_pcs == _DM_RAISED_C, slot.raised_natural_pcs


def check_minor_v_upgrades_into_a_third_that_is_not_a_fifth_below() -> None:
    """v -> III, the commonest destination of Bach's NATURAL cases (19.4%) and the one
    the best conditional tested would have excluded. It upgrades."""
    slot: HarmonicSlot = _resolve(key="Dm", degrees=[5, 3])[0]
    assert slot.chord_pcs == _DM_V_DOMINANT, slot.chord_pcs
    assert slot.function == "D", slot.function


def check_minor_v_upgrades_as_the_last_slot_with_no_successor_at_all() -> None:
    """The old rule's `i + 1 >= len(protos)` guard denied the raise to a final slot.
    A minor key area's dominant does not need a successor to be a dominant."""
    slot: HarmonicSlot = _resolve(key="Dm", degrees=[1, 5])[1]
    assert slot.numeral == "V", slot.numeral
    assert slot.chord_pcs == _DM_V_DOMINANT, slot.chord_pcs


def check_minor_v_still_upgrades_when_it_does_resolve_down_a_fifth() -> None:
    """The unamended half: v -> i was already a functioning dominant and stays one."""
    slot: HarmonicSlot = _resolve(key="Dm", degrees=[5, 1])[0]
    assert slot.chord_pcs == _DM_V_DOMINANT, slot.chord_pcs


# ---------------------------------------------------------------------------
# Fixtures the rule MUST REJECT
# ---------------------------------------------------------------------------


def check_the_minor_subtonic_vii_is_not_upgraded() -> None:
    """Degree 7 is D-function in BOTH modes, so a rule written on `function == "D"`
    alone would sweep it in. The ruling names the key area's DOMINANT; the minor VII
    is the subtonic. In D minor its natural triad is C-E-G (pcs 0/4/7) and it must
    stay exactly that -- no raise, numeral VII."""
    slot: HarmonicSlot = _resolve(key="Dm", degrees=[7, 1])[0]
    assert slot.numeral == "VII", slot.numeral
    assert slot.chord_pcs == frozenset({0, 4, 7}), slot.chord_pcs
    assert slot.raised_natural_pcs == frozenset(), slot.raised_natural_pcs


def check_a_minor_tonic_is_not_upgraded() -> None:
    """i in D minor is D-F-A (pcs 2/5/9), no raise. A tonic is never a dominant."""
    slot: HarmonicSlot = _resolve(key="Dm", degrees=[1, 5])[0]
    assert slot.numeral == "i", slot.numeral
    assert slot.raised_natural_pcs == frozenset(), slot.raised_natural_pcs


def check_a_minor_predominant_is_not_upgraded() -> None:
    """iv in D minor is G-A#-D (pcs 7/10/2), no raise."""
    slot: HarmonicSlot = _resolve(key="Dm", degrees=[4, 5])[0]
    assert slot.numeral == "iv", slot.numeral
    assert slot.raised_natural_pcs == frozenset(), slot.raised_natural_pcs


def check_the_natural_minor_v_is_no_longer_reachable_by_any_successor() -> None:
    """The regression fixture for a revert. Every successor degree is tried; not one
    may leave the A-C-E natural triad standing."""
    natural: list[int] = [
        d for d in (1, 2, 3, 4, 5, 6, 7)
        if _resolve(key="Dm", degrees=[5, d])[0].chord_pcs == _DM_V_NATURAL
    ]
    assert natural == [], f"minor v stayed natural before degrees {natural}"


# ---------------------------------------------------------------------------
# The major control -- why the amendment is scoped to one mode
# ---------------------------------------------------------------------------


def check_major_degree_five_is_untouched_by_the_amendment() -> None:
    """In a MAJOR local key the plain diatonic degree-5 triad ALREADY is the dominant
    (C major's G-B-D contains B, the leading tone), which is why our major slots carried
    it at 100% while minor carried it at 0%. Forcing therefore changes no pitch there,
    and the amendment deliberately does not reach it: what a major force still decides
    is only whether the slot DRAWS its quality (S18), and that is unamended.

    This is a control, not a tautology -- it fails if someone widens the mode test to
    both modes AND the draw path later diverges, and it documents the 4.6-point
    distinction Bach makes between the modes here against the 100-point one the engine
    used to make."""
    resolving: HarmonicSlot = _resolve(key="C", degrees=[5, 1])[0]
    stranded: HarmonicSlot = _resolve(key="C", degrees=[5, 6])[0]
    assert resolving.chord_pcs == frozenset({7, 11, 2}), resolving.chord_pcs
    assert stranded.chord_pcs == resolving.chord_pcs, stranded.chord_pcs
    assert stranded.numeral == resolving.numeral == "V"
    assert stranded.raised_natural_pcs == frozenset(), stranded.raised_natural_pcs
