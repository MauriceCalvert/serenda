"""The SURFACE rules a frame's sections sound (see common.domain facade; `docs/Tier3_Design/violin_prelude.md`
S11.3, S11.4, S11.5; `cello_prelude_passage.md` S5.4 G1, G2).

The typed reading of the surface half of a slice's `passages.yaml` (`solo_line_passage_rules.surface_rules`),
every value out of a record the loader held to its provenance. A passage's FIGURE is an explicit cycle -- one
tuple of RANK names per beat, a bar long -- never a modulus on a slot index (L028): a fall's ranks are its bass
and the chord's three members over it, rising (`FALL_RANKS`); a pin passage's are its walker, its pin and the
other rank (`PIN_RANKS`). A section that sounds no passage sounds a GESTURE (`GESTURES`). Every figure, head and
summit run is keyed by METRE (G1): a bar of 4/4 is not a bar of 3/4, so each metre the frame draws states its own.

The invariants the surface stands on are held here, on any `SurfaceRules` however it was built: a fall sounds
every rank, and its bass on slot 1 and every P slots after, nowhere else, P dividing the bar -- the lowest note
on the same beats bar after bar (G2: V1's bass once a bar is P = the bar; the 4/4 half-bar clock P = 8; a bass on
every beat of 3/4 P = 4); a pin passage's walker is on slot 1 and its pin at the same positions of every beat; a
cycle that restates one beat throughout is an OPEN string's only -- on a stopped pin it is a literal rut, which
the checker's P1 refuses; and every record names the same metres. Each cycle is held before the metres are, so a
cycle refuses for its own fault.
"""
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction

from common.domain_frame import PIN_KINDS

FALL_RANKS = ("bass", "inner", "upper", "top")    # a fall's ranks, lowest first: the bass, then the chord over it
PIN_RANKS = ("walker", "pin", "other")            # a pin passage's ranks
GESTURES = ("head", "summit", "final")            # what a section sounds when it sounds no passage
Cycle = tuple[tuple[str, ...], ...]               # a figure: one tuple of rank names per beat
Metre = tuple[int, int]                           # (beats, unit): a per-metre record's key
HeadFigure = tuple[tuple[int, int], ...]          # an opening: (member, steps) per note
_BASS, _WALKER, _PIN = FALL_RANKS[0], PIN_RANKS[0], PIN_RANKS[1]
_OPEN = PIN_KINDS[0]


@dataclass(frozen=True)
class SurfaceRules:
    """The grain every laid note lasts; per metre, each passage's figure (a fall's, and a pin passage's by pin
    kind); the re-fit rules of the other rank and of a fall; per metre, the opening's figures by length in bars
    and the summit's run in scale steps; the summit's resolution rule; and the last bar's rule."""
    grain:       Fraction
    fall:        Mapping[Metre, Cycle]
    pins:        Mapping[str, Mapping[Metre, Cycle]]
    other_refit: str
    fall_refit:  str
    heads:       Mapping[Metre, Mapping[int, HeadFigure]]
    summit_run:  Mapping[Metre, int]
    resolution:  str
    final:       str

    def __post_init__(self) -> None:
        assert self.grain > 0, f"a surface needs a positive grain, got {self.grain}"
        for cycle in self.fall.values():
            ranks = [rank for beat in cycle for rank in beat]
            assert set(ranks) == set(FALL_RANKS), f"a fall sounds every rank of {FALL_RANKS}; got {cycle}"
            at = [slot for slot, rank in enumerate(ranks) if rank == _BASS]
            period = at[1] - at[0] if len(at) > 1 else len(ranks)
            assert len(ranks) % period == 0 and at == list(range(0, len(ranks), period)), (
                f"a fall sounds its bass on slot 1 and every P slots after, nowhere else, P dividing the bar -- "
                f"its bass ONCE, on slot 1 when P is the bar, twice when P is half of it -- so the lowest note lands "
                f"on the same beats bar after bar (G2); got {cycle}")
        assert set(self.pins) == set(PIN_KINDS), (
            f"a pin passage has a cycle per kind {PIN_KINDS}, got {sorted(self.pins)}")
        for kind, cycle in ((kind, c) for kind, by_metre in self.pins.items() for c in by_metre.values()):
            ranks = [rank for beat in cycle for rank in beat]
            places = {tuple(slot for slot, rank in enumerate(beat) if rank == _PIN) for beat in cycle}
            assert set(ranks) == set(PIN_RANKS) and ranks[0] == _WALKER, (
                f"the {kind} pin cycle sounds every rank of {PIN_RANKS}, its walker on slot 1; got {cycle}")
            assert len(places) == 1 and () not in places, (
                f"the {kind} pin cycle sounds its pin at the SAME positions of every beat; got {cycle}")
            assert kind == _OPEN or len(set(cycle)) > 1, (
                f"the {kind} pin cycle restates one beat throughout: that is an open string's PEDAL only -- on a "
                f"stopped pin it is a literal rut (P1 refuses it); got {cycle}")
        metres = set(self.fall)
        assert metres and all(set(table) == metres for table in (self.heads, self.summit_run, *self.pins.values())), (
            f"every surface record names the same metres, the fall's {sorted(metres)}: heads {sorted(self.heads)}, "
            f"summit runs {sorted(self.summit_run)}, pins {[sorted(t) for t in self.pins.values()]}")
        assert all(run >= 1 for run in self.summit_run.values()) and all(self.heads.values()), (
            f"every metre has a summit run of at least one step and a head, got {dict(self.summit_run)} and "
            f"{[(m, sorted(h)) for m, h in self.heads.items()]}")
