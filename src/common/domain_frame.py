# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""The FRAME a solo line's passage engine plans (see common.domain facade;
`docs/Tier3_Design/violin_prelude.md` S11.2, S11.6).

Two objects, because two decisions: what the SEED decides before any key exists, and what the KEY and the
instrument then fix.

`FrameDraw` is key-free: the slice it was drawn from and the seed, the metre, the mode, the head's length,
the departure's timing, the MIDDLE it drew (the optional sections it keeps, `cello_prelude_passage.md` S5.4 G11;
empty where the slice states no middle pool), and the frame's sections in the order they sound with their bars
(`solo_line_frame.drawn_frame`). A pre-registration reads it from its trace line before a walk or a note
exists (S11.12).

`FramePlan` is that draw PLACED in a key on an instrument (`solo_line_frame.placed_frame`): the piece's
coordinates -- the lowest tonic and the lowest dominant at or above the lowest open string, and the apex --
the placement candidate it took, the resolved passages, and `walk`, the `WalkPlan` the harmonic walk reads.
`FrameWalkView` carries the ten fields the walk chain reads (`common.domain_walk_plan`) and the line
engine's own conditioning of it: `admits` (1-based bar -> the roots its surface can stand on there),
`guarded` (the bars a second consecutive hold may not enter), `unheld` (guarded bar -> the roots, pitch classes,
no hold may enter it on at all; a bar refusing none is not named, `cello_prelude_passage.md` S12) and `plain`
(the bars that never become an applied dominant). Bars are 1-based and inclusive, as every plan part states them.
"""
from collections.abc import Mapping
from dataclasses import dataclass

from common.domain_model_parts import (PITCH_CLASSES, PlanBars, PlanPedal, PlanPhase, PlanRegion, assert_span,
                                       assert_tiles)

MODES = ("major", "minor")
FIGURES = ("fall", "pin")          # a held broken chord over its bass; a pin against a walking voice
PIN_KINDS = ("open", "stopped")
SIDES = ("below", "above")         # where a pin passage's walker lies, against its pin
# A drawn figure (violin_prelude.md S13.10): (section role, its kind -- `fall` or a pin kind -- and its cycle, one
# tuple of rank names per beat). Typed here as plain tuples: `common.domain_passage_rules` imports this module.
DrawnFigure = tuple[str, str, tuple[tuple[str, ...], ...]]


@dataclass(frozen=True)
class FrameDraw:
    """The key-free frame: `middle` the optional sections the draw keeps, `roles` the sections in the order they
    sound, each with its bars. `lengths` are the bar counts the draw gave each pooled length record, and `figures`
    each passage section's drawn cycle, a pin section's one per pin kind (S13.10); both empty where the slice pools
    none, and the surface then sounds the slice's fixed figures."""
    slice_name: str
    seed:       int
    metre:      tuple[int, int]
    mode:       str
    head:       int
    timing:     str
    middle:     tuple[str, ...]
    roles:      tuple[tuple[str, int], ...]
    lengths:    tuple[tuple[str, int], ...] = ()
    figures:    tuple[DrawnFigure, ...] = ()

    def figure(self, *, role: str, kind: str) -> tuple[tuple[str, ...], ...] | None:
        """The cycle drawn for `role` as `kind`, or None where the draw drew none."""
        found = [cycle for r, k, cycle in self.figures if (r, k) == (role, kind)]
        assert len(found) <= 1, f"a frame draw holds one {kind} figure for {role!r}, got {found}"
        return found[0] if found else None

    def __post_init__(self) -> None:
        assert self.mode in MODES, f"a frame draw's mode is one of {MODES}, got {self.mode!r}"
        assert self.roles and all(isinstance(role, str) and type(bars) is int and bars >= 1
                                  for role, bars in self.roles), (
            f"a frame draw's roles are (section, bars >= 1) pairs, got {self.roles}")
        assert len({role for role, _bars in self.roles}) == len(self.roles), (
            f"a frame draw names each section once, got {[role for role, _bars in self.roles]}")
        assert isinstance(self.middle, tuple) and set(self.middle) <= {role for role, _bars in self.roles} and all(
            isinstance(role, str) for role in self.middle), (
            f"a frame draw's middle is a tuple of the sections it keeps, each among its roles; got {self.middle!r}")

    @property
    def bars(self) -> int:
        return sum(bars for _role, bars in self.roles)


@dataclass(frozen=True)
class Passage:
    """One placed passage. A `fall` is a held broken chord over `bass` (None where the bass is free); a `pin`
    sounds `pin` (an `open` or `stopped` string) against `walker`, one pitch per bar, on its `side`."""
    role:      str
    figure:    str
    first_bar: int
    last_bar:  int
    bass:      int | None
    pin:       int | None
    pin_kind:  str | None
    side:      str | None
    walker:    tuple[int, ...]

    def __post_init__(self) -> None:
        assert_span(first_bar=self.first_bar, last_bar=self.last_bar, what=f"passage {self.role!r}")
        assert self.figure in FIGURES, f"passage {self.role!r}: its figure is one of {FIGURES}, got {self.figure!r}"
        assert self.figure == "pin" or (self.pin, self.pin_kind, self.side, self.walker) == (None, None, None, ()), (
            f"fall passage {self.role!r} carries a pin, a walker or a side: {self}")
        assert self.figure == "fall" or (
            type(self.pin) is int and self.bass is None and self.pin_kind in PIN_KINDS and self.side in SIDES
            and len(self.walker) == self.last_bar - self.first_bar + 1), (
            f"pin passage {self.role!r} needs a pin, its kind among {PIN_KINDS}, a side among {SIDES} and one "
            f"walker pitch per bar, and no bass: {self}")


@dataclass(frozen=True)
class FrameWalkView:
    """The frame as the harmonic walk reads it (a `WalkPlan`), with the line engine's conditioning."""
    model:         str
    metre:         tuple[int, int]
    bars:          int
    home_key:      str
    arch:          tuple[PlanBars, ...]
    phases:        tuple[PlanPhase, ...]
    regions:       tuple[PlanRegion, ...]
    pedals:        tuple[PlanPedal, ...]
    block:         int
    phase_degrees: tuple[tuple[str, tuple[str, ...]], ...]
    admits:        Mapping[int, frozenset[int]]
    guarded:       frozenset[int]
    unheld:        Mapping[int, frozenset[int]]
    plain:         frozenset[int]

    def __post_init__(self) -> None:
        for spans, what in ((self.arch, "arch"), (self.phases, "phases"), (self.regions, "key regions")):
            assert_tiles(spans=spans, bars=self.bars, what=what)
        assert 0 <= self.block < len(self.pedals) and self.pedals[self.block].block, (
            f"{self.model}: the dominant block must index a pedal BLOCK, got {self.block} of {self.pedals}")
        named = set(self.admits) | self.guarded | set(self.unheld) | self.plain
        assert all(type(bar) is int and 1 <= bar <= self.bars for bar in named), (
            f"{self.model}: the walk's conditioning names bars {sorted(named)} outside 1-{self.bars}")
        assert set(self.unheld) <= self.guarded and all(roots and all(
            type(r) is int and 0 <= r < PITCH_CLASSES for r in roots) for roots in self.unheld.values()), (
            f"{self.model}: `unheld` maps GUARDED bars to the roots no hold may enter them on, each a non-empty set of "
            f"pitch classes 0-{PITCH_CLASSES - 1}; got {dict(self.unheld)} against guarded bars {sorted(self.guarded)}")


@dataclass(frozen=True)
class FramePlan:
    """A frame draw placed in `home_key`: coordinates, the candidate taken, its passages and its walk."""
    draw:      FrameDraw
    home_key:  str
    tonic:     int
    dominant:  int
    apex:      int
    compass:   tuple[int, int]
    candidate: int
    skipped:   int
    passages:  tuple[Passage, ...]
    walk:      FrameWalkView

    def __post_init__(self) -> None:
        assert self.compass[0] <= self.tonic < self.apex <= self.compass[1], (
            f"{self.walk.model} in {self.home_key}: tonic {self.tonic} and apex {self.apex} must lie inside "
            f"the compass {self.compass}")
        assert self.walk.bars == self.draw.bars and self.walk.home_key == self.home_key, (
            f"{self.walk.model}: the walk's {self.walk.bars} bars in {self.walk.home_key} are not the draw's "
            f"{self.draw.bars} in {self.home_key}")
        assert self.candidate >= 1 and 0 <= self.skipped < self.candidate, (
            f"{self.walk.model}: candidate {self.candidate} taken after {self.skipped} skipped")
