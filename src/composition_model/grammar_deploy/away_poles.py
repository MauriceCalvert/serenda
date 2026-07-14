"""The away-pole domain as concrete keys (doc SS4 ModeMixin, build step 9 B2).

Resolves the drawn away-pole residual to CONCRETE local keys given the home key.
For a MINOR home the domain is {relative-major, minor-dominant} -- e.g. Am ->
(C, Em) -- matching the doc's minor away-pole rule; for a MAJOR home {dominant,
relative-minor}. Reuses key_planner's mode-preserving relations (A007). The E-major
dominant a retransition wants is NOT a key here: the raised leading tone is the
grid's seam tonicisation, so the mode-preserving minor dominant is the right KEY.
"""
from planner.key_planner import dominant, relative

_MINOR = "minor"


def away_poles_for(*, home_key: str, mode: str) -> tuple[str, ...]:
    """The ordered concrete away-pole candidates for a home key + mode."""
    rel: str = relative(home_key)
    dom: str = dominant(home_key)
    return (rel, dom) if mode == _MINOR else (dom, rel)
