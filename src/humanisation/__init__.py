"""Deterministic expressive-performance layer (docs/Tier5_Guides/humanisation.md).

Ported from the retired andante project. Runs AFTER composition: the
checker and scorer see the mechanical notes; this layer shapes only the
rendered performance (micro-timing, velocity, articulation). It is
deterministic by construction (A005) — the andante stochastic-drift and
touch-variation models, the only RNG sources, were deliberately dropped.
"""
from humanisation.engine import HumanisedNote, humanise
from humanisation.profile import HumanisationProfile, load_profile

__all__ = [
    "HumanisedNote",
    "humanise",
    "HumanisationProfile",
    "load_profile",
]
