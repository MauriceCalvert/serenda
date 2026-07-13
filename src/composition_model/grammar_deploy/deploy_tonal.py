"""Tonal-journey resolution -- symbolic Region to a concrete local key (doc SS6 stage 7).

A pure total map over the Region enum given the drawn home key + away pole. The
home FUNCTION regions (home and dominant_of_home) both resolve to the home key --
dominant_of_home is a harmonic FUNCTION that surfaces as the GATHER pedal degree
5, never a modulation -- so a single-key prelude sounds every span in home_key.
The away regions resolve to the drawn away pole (the RoundedBinary two-key
journey). An unmapped region is a located hard error, never a silent default.
"""
from baroque_grammar.plan import Plan
from baroque_grammar.sigma_state import Region

_HOME_REGIONS = frozenset({Region.home, Region.dominant_of_home})
_AWAY_REGIONS = frozenset({Region.away1, Region.away2})


def resolve_key(*, region: "Region | None", plan: Plan) -> str:
    """The concrete local key a span sounds in, from its symbolic region."""
    if region is None or region in _HOME_REGIONS:
        return plan.home_key
    if region in _AWAY_REGIONS:
        assert plan.away_pole is not None, (
            f"region {region} needs a drawn away_pole, but the plan has none")
        return plan.away_pole
    assert False, (
        f"no key resolution for region {region} -- extend deploy_tonal for the form "
        f"that reaches it (no silent default)")
