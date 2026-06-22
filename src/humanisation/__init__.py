"""Deterministic expressive-performance layer (docs/Tier5_Guides/humanisation.md).

Ported from the retired andante project. Runs AFTER composition: the
checker and scorer see the mechanical notes; this layer shapes only the
rendered performance (micro-timing, velocity, articulation). It is
deterministic today only because the andante stochastic-drift and
touch-variation models — the only RNG sources — are not yet built. They are
permitted, not forbidden: the 2026-06-22 operator ruling holds that A005
bounds the engraved music (composition / .note / score), not this
performance pass, so a true render-time RNG may be added here (plan C3).
"""
from humanisation.engine import HumanisedNote, humanise
from humanisation.profile import HumanisationProfile, load_profile

__all__ = [
    "HumanisedNote",
    "humanise",
    "HumanisationProfile",
    "load_profile",
]
