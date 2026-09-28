"""The dominant prep's gating predicate and its AUTHORED stop (#0527).

`takes_dominant_prep` is the one predicate both the prep pass and the device schedule's body planner
read to know which cadences take the prep. It replaced two inline tests in the pass (a two-bar
cadence only; never a self-prepared template, #0053), so over its whole domain -- every cadence
length a fixture can state and every template name `common.constants` knows, plus the type default
None -- it must answer exactly as that gating did.

`_apply_dominant_prep` now stops its zone at an AUTHORED bar -- a bar whose harmony the composition
model writes itself (the device schedule's gather, whose V7 ... I over its pedal IS the approach).
Falsifiable both ways: with the two prep bars authored the pass stamps nothing and returns the protos
untouched; with only the earlier one authored the zone is the later bar alone, which carries the V/V;
and with nothing authored the same call DOES stamp V/V then V (the must-reject: an authored set the
pass ignored would pass the first fixture only if the zone were already empty).
"""
from fractions import Fraction
from types import SimpleNamespace

from common.constants import (
    CADENCE_TEMPLATE_FOR_TYPE,
    CADENCE_TEMPLATES_SELF_PREPARED,
    FIGURE_FAMILY_GESTURE,
    TRILL_WRITTEN_OUT_TEMPLATES,
)
from common.domain import CadenceSpec
from common.testing.dto_builders import a_cadence_spec
from planner.harmonic_planner_dominant import _apply_dominant_prep, takes_dominant_prep
from planner.harmonic_planner_proto import Proto
from planner.key_planner import dominant

_BL: Fraction = Fraction(1)                   # one whole-bar slot per bar (4/4)
_HOME: str = "C"
_TOTAL_BARS: int = 6
_CADENCE_BARS: int = 2                        # the only length that takes a prep
_CADENCE_LENGTHS: tuple[int, ...] = (1, 2, 3)
# The final cadence closes on the last bar and spans the two before it: bars 5-6. Its prep zone is
# the two bars before the cadence, V/V on the earlier and V on the later.
_VV_BAR: int = _TOTAL_BARS - _CADENCE_BARS - 1
_V_BAR: int = _TOTAL_BARS - _CADENCE_BARS
_PREP_BARS: frozenset[int] = frozenset({_VV_BAR, _V_BAR})
_PLAIN_DEGREES: tuple[int, ...] = (1, 4, 6, 2)    # the body's walked roots, bars 1-4 (any non-dominant)
_DOMINANT_DEGREE: int = 5
_TEMPLATE_NAMES: frozenset[str] = (
    CADENCE_TEMPLATES_SELF_PREPARED | frozenset(CADENCE_TEMPLATE_FOR_TYPE.values())
    | TRILL_WRITTEN_OUT_TEMPLATES)
# One of each answer by name: the trill close opens on the tonic (NOT self-prepared, takes the prep),
# the PAC default opens on its own pre-dominant (self-prepared, #0053).
_TRILLATA: str = "cadenza_trillata"
_PAC_DEFAULT: str = CADENCE_TEMPLATE_FOR_TYPE["PAC"]


def _old_gate(*, bars: int, template: "str | None") -> bool:
    """The gating the pass carried inline before the predicate existed, restated as the oracle."""
    if bars != _CADENCE_BARS:
        return False
    if template in CADENCE_TEMPLATES_SELF_PREPARED:
        return False
    return True


def check_takes_dominant_prep_is_the_old_gating_over_its_whole_domain() -> None:
    answers: set[bool] = set()
    for bars in _CADENCE_LENGTHS:
        for template in (None, *sorted(_TEMPLATE_NAMES)):
            spec: CadenceSpec = a_cadence_spec(bars=bars, template=template)
            got: bool = takes_dominant_prep(cadence=spec)
            assert got == _old_gate(bars=bars, template=template), (bars, template, got)
            answers.add(got)
    assert answers == {True, False}, "the domain must hold both answers, or the oracle binds nothing"
    assert _TRILLATA in _TEMPLATE_NAMES and _PAC_DEFAULT in CADENCE_TEMPLATES_SELF_PREPARED
    assert takes_dominant_prep(cadence=a_cadence_spec(bars=_CADENCE_BARS, template=_TRILLATA)), (
        "cadenza_trillata opens on the tonic: it is NOT self-prepared and takes the prep")
    assert not takes_dominant_prep(cadence=a_cadence_spec(bars=_CADENCE_BARS, template=_PAC_DEFAULT))


def _proto(bar: int, degree: int) -> Proto:
    return Proto(
        start=(bar - 1) * _BL, end=bar * _BL, local_key=_HOME, root_degree=degree,
        force_dominant=False, secondary_target=None, numeral_override=None,
        is_dominant_prep=False,
    )


def _plan() -> tuple[list[Proto], dict[int, tuple[str, object]], list[CadenceSpec]]:
    """Bars 1-4 a figuration body, bars 5-6 the final two-bar cadence (type default template)."""
    cadence: CadenceSpec = a_cadence_spec(bar=_TOTAL_BARS, bars=_CADENCE_BARS, local_key=_HOME)
    body: list[Proto] = [_proto(bar, degree) for bar, degree in enumerate(_PLAIN_DEGREES, start=1)]
    close: list[Proto] = [_proto(bar, _DOMINANT_DEGREE if bar == _V_BAR + 1 else 1)
                          for bar in range(_V_BAR + 1, _TOTAL_BARS + 1)]
    spec: SimpleNamespace = SimpleNamespace(figure_family=FIGURE_FAMILY_GESTURE)
    owner: dict[int, tuple[str, object]] = {
        bar: ("figuration", spec) if bar <= _V_BAR else ("cadence", cadence)
        for bar in range(1, _TOTAL_BARS + 1)}
    return body + close, owner, [cadence]


def _prep(*, authored: frozenset[int]) -> tuple[list[Proto], list[Proto]]:
    protos, owner, cadences = _plan()
    out: list[Proto] = _apply_dominant_prep(
        protos=protos, cadences=cadences, owner=owner, total_bars=_TOTAL_BARS, bl=_BL,
        authored=authored)
    return protos, out


def check_an_authored_prep_zone_stamps_nothing() -> None:
    """The gather owns the two bars before the final cadence: no prep is stamped there, and no
    proto anywhere changes."""
    protos, out = _prep(authored=_PREP_BARS)
    assert out == protos
    assert not any(p.is_dominant_prep for p in out)


def check_the_zone_stops_at_an_authored_bar() -> None:
    """Only the earlier prep bar authored: the zone is the later bar alone, and the final prep's
    single bar carries the V/V (#0049's collapse); the authored bar is left exactly as planned."""
    protos, out = _prep(authored=frozenset({_VV_BAR}))
    assert out[_VV_BAR - 1] == protos[_VV_BAR - 1]
    stamped: Proto = out[_V_BAR - 1]
    assert stamped.is_dominant_prep and stamped.numeral_override == "V/V", stamped
    assert stamped.secondary_target == dominant(key=_HOME), stamped


def check_an_unauthored_prep_zone_is_stamped_vv_then_v() -> None:
    """Must reject: the same call with nothing authored DOES stamp -- so the empty result above is
    the authored stop, not a zone that was empty anyway."""
    protos, out = _prep(authored=frozenset())
    vv: Proto = out[_VV_BAR - 1]
    v: Proto = out[_V_BAR - 1]
    assert vv.is_dominant_prep and vv.numeral_override == "V/V", vv
    assert vv.secondary_target == dominant(key=_HOME) and vv.root_degree == _DOMINANT_DEGREE, vv
    assert v.is_dominant_prep and v.force_dominant and v.secondary_target is None, v
    assert v.root_degree == _DOMINANT_DEGREE, v
    untouched: list[int] = [i for i in range(_TOTAL_BARS) if i + 1 not in _PREP_BARS]
    assert all(out[i] == protos[i] for i in untouched)
