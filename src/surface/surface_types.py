"""The surface algebra's shared types + the five family interfaces (surface_algebra.md S4).

A new sub-genre is a DECLARATION (`SurfaceRecipe`) over reusable note-making primitives, not a new
renderer. The five families each consume/produce the figuration-family pre-spelling tuple `RawNote =
(onset, duration, natural_midi, degree)` and `RawVoices`, so the shared `spell_and_emit` tail is
untouched (A007). The interfaces are keyword-only (L020) and emerge from the two real users (the
arioso + the siciliano, S7.4); they carry exactly what those primitives need -- the arioso `span`,
`plan`, and head `cell` -- rather than a register profile, because a line is its ROLE not a register.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Callable

from common.domain_line_plan import RawNote as RawNote    # re-export: RawNote's one home (L017)
from common.domain_surface import SurfaceRecipe    # re-export: the DOMAIN recipe (A009-clean)
from register.melody_skeleton import MelodyFrame

__all__ = [
    "RawNote", "RawVoices", "SurfaceFrame", "SurfaceRecipe",
    "Rhythm", "Deploy", "Accompany", "Voicer", "RegisterLayout",
]

# The pre-spelling tuple form the shared tail consumes (figuration/_emit.py). The surface produces
# these; the arioso primitives' dataclass RawNote is converted at each wrapper's boundary.
RawVoices = dict[int, list[RawNote]]


@dataclass(frozen=True)
class SurfaceFrame:
    """The register frame a `register_layout` entry produces (S4.5): the per-bar melody frame plus the
    per-voice sounding ranges and the voice split (lead vs accompaniment). Injected into every family."""
    melody_frame: MelodyFrame
    ranges:       dict[int, tuple[int, int]]
    lead_voice:   int
    acc_voices:   tuple[int, ...]


# The five frozen family interfaces (S4). Keyword-only; each pulls what it needs from the ctx bundle
# render_surface passes, mirroring the realizer's RealizeCtx pattern (one bundle, per-family reads).
Rhythm = Callable[..., list[list[Fraction]]]        # (*, span, frame, metre, bl, plan) -> per-bar durs
Deploy = Callable[..., list[RawNote]]               # (*, cell, frame, rhythm, grid, span, plan, metre, departure)
Accompany = Callable[..., RawVoices]                # (*, lead, span, frame, grid, ranges, voicer, placed)
Voicer = Callable[..., list[tuple[int, int, int]]]  # the voice-leading service injected into Accompany
RegisterLayout = Callable[..., SurfaceFrame]        # (*, spec, scoring, bar_length, metre, harmonic_grid)
