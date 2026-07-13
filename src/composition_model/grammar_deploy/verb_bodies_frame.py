"""Realisation bodies for the frame verbs GATHER and CLOSE (build step 9).

GATHER holds a pedal on degree 5 (dominant, target_region=dominant_of_home) or 1
(tonic, target_region=home) -- one verb, the degree chosen by a TOTAL region map
with an explicit assert (no silent default). CLOSE emits NO figuration span: it
reserves the terminal-cadence window, which the shared driver renders from the
CadenceSpec. Both registered at import.
"""
from common.constants_figuration import VALID_FIGURE_FAMILIES
from common.domain import FigurationSpec, GestureCell

from baroque_grammar.phase import Phase
from baroque_grammar.sigma_state import Region
from baroque_grammar.verb_contract import register_body
from baroque_grammar.verb_name import Verb

_PEDAL_FAMILY = "pedal"
assert _PEDAL_FAMILY in VALID_FIGURE_FAMILIES, f"{_PEDAL_FAMILY!r} is not a known figure family"
_LEAD_VOICE = 0
_PEDAL_LEAD = "soprano"
_DOMINANT_DEGREE = 5
_TONIC_DEGREE = 1
_DEGREE_BY_REGION = {Region.dominant_of_home: _DOMINANT_DEGREE, Region.home: _TONIC_DEGREE}


def _pedal_degree(*, region: "Region | None") -> int:
    degree = _DEGREE_BY_REGION.get(region)
    assert degree is not None, (
        f"GATHER target_region {region} has no pedal degree -- extend _DEGREE_BY_REGION")
    return degree


def _gather_body(
    *, phase: Phase, start_bar: int, bars: int, from_key: str, cell: GestureCell,
) -> FigurationSpec:
    """A held pedal span (all-drone) on the region's degree; the figure spins above.

    GATHER is the SANCTIONED exception to the cell-derived-surface rule (doc SS1): its
    contribution is the sustained pedal (the tonal skeleton), and its above-pedal
    figuration is the proven pedal-family renderer, not a cell derivation -- required
    so the arch matches the shipped prelude's pedal spans (SS10). ``cell`` is unused."""
    degree = _pedal_degree(region=phase.get(key="target_region"))
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=from_key, lead_voice=_LEAD_VOICE,
        progression=(degree,) * bars, figure_family=_PEDAL_FAMILY,
        lead_role=_PEDAL_LEAD, pedal_degree=degree)


def _close_body(
    *, phase: Phase, start_bar: int, bars: int, from_key: str, cell: GestureCell,
) -> "FigurationSpec | None":
    """No span -- reserve the terminal-cadence window (the shared driver stamps it)."""
    return None


register_body(verb=Verb.GATHER, body=_gather_body)
register_body(verb=Verb.CLOSE, body=_close_body)
