"""The SURFACE rules a frame's sections sound (see common.domain facade; `docs/Tier3_Design/violin_prelude.md`
S11.3, S11.4, S11.5).

The typed reading of the surface half of a slice's `passages.yaml` (`solo_line_passage_rules.surface_rules`),
every value out of a record the loader held to its provenance. A passage's FIGURE is an explicit cycle -- one
tuple of RANK names per beat, a bar long -- never a modulus on a slot index (L028): a fall's ranks are its bass
and the chord's three members over it, rising (`FALL_RANKS`); a pin passage's are its walker, its pin and the
other rank (`PIN_RANKS`). A section that sounds no passage sounds a GESTURE (`GESTURES`).

The invariants the surface stands on are held here, on any `SurfaceRules` however it was built: a fall sounds
its bass once, on slot 1 (the lowest note lands on the same beat bar after bar); a pin passage's walker is on
slot 1 and its pin at the same positions of every beat; and a cycle that restates one beat throughout is an
OPEN string's only -- on a stopped pin it is a literal rut, which the checker's P1 refuses.
"""
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction

from common.domain_frame import PIN_KINDS

FALL_RANKS = ("bass", "inner", "upper", "top")    # a fall's ranks, lowest first: the bass, then the chord over it
PIN_RANKS = ("walker", "pin", "other")            # a pin passage's ranks
GESTURES = ("head", "summit", "final")            # what a section sounds when it sounds no passage
Cycle = tuple[tuple[str, ...], ...]               # a figure: one tuple of rank names per beat
_BASS, _WALKER, _PIN = FALL_RANKS[0], PIN_RANKS[0], PIN_RANKS[1]
_OPEN = PIN_KINDS[0]


@dataclass(frozen=True)
class SurfaceRules:
    """The grain every laid note lasts; each passage's figure (a fall's, and a pin passage's by pin kind); the
    re-fit rules of the other rank and of a fall; the opening's figures by length in bars, as (member, steps)
    per note; the summit's run in scale steps and its resolution rule; and the last bar's rule."""
    grain:       Fraction
    fall:        Cycle
    pins:        Mapping[str, Cycle]
    other_refit: str
    fall_refit:  str
    heads:       Mapping[int, tuple[tuple[int, int], ...]]
    summit_run:  int
    resolution:  str
    final:       str

    def __post_init__(self) -> None:
        assert self.grain > 0 and self.summit_run >= 1 and self.heads, (
            f"a surface needs a positive grain, a summit run of at least one step and a head, got {self.grain}, "
            f"{self.summit_run}, {sorted(self.heads)}")
        fall = [rank for beat in self.fall for rank in beat]
        assert set(fall) == set(FALL_RANKS) and fall.count(_BASS) == 1 and fall[0] == _BASS, (
            f"a fall sounds every rank of {FALL_RANKS} and its bass ONCE, on slot 1, so the lowest note lands on "
            f"the same beat bar after bar; got {self.fall}")
        assert set(self.pins) == set(PIN_KINDS), f"a pin passage has a cycle per kind {PIN_KINDS}, got {sorted(self.pins)}"
        for kind, cycle in self.pins.items():
            ranks = [rank for beat in cycle for rank in beat]
            places = {tuple(slot for slot, rank in enumerate(beat) if rank == _PIN) for beat in cycle}
            assert set(ranks) == set(PIN_RANKS) and ranks[0] == _WALKER, (
                f"the {kind} pin cycle sounds every rank of {PIN_RANKS}, its walker on slot 1; got {cycle}")
            assert len(places) == 1 and () not in places, (
                f"the {kind} pin cycle sounds its pin at the SAME positions of every beat; got {cycle}")
            assert kind == _OPEN or len(set(cycle)) > 1, (
                f"the {kind} pin cycle restates one beat throughout: that is an open string's PEDAL only -- on a "
                f"stopped pin it is a literal rut (P1 refuses it); got {cycle}")
