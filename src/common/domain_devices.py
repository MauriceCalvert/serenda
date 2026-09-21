# Degree convention: 1-based (tonic=1, leading tone=7)
# Key string convention: uppercase root = major, lowercase root + "m" = minor

"""A HARMONIC DEVICE as a SHAPE, which is what lets one be laid at bars it was not written at.

`cello_prelude_rules_layer.md` S10 measures the device: a PERIOD-2 RUN, two root-motion classes
alternating down a chain of chords. The mine held each run at its own bar numbers, so a form
realised at other bars had nothing to walk -- an offset list is the same device without a home.

WHY THE WHOLE SHAPE IS ONE RECORD. Its classes, its length and its chord offsets are drawn together
and never separately. That is S9's ruling applied one layer down: a band over `bars_per_phase` drew
from a void because six preludes are six decisions and not a sample, and the same is true of
nineteen runs. A length drawn from [5, 10] and a class pair drawn from a histogram would compose a
device nobody wrote.

WHERE ONE GOES is measured, not assumed, and the measurement is mostly a refutation. A run is a
HARMONIC object: 14 of 19 lie inside one key region. It is not a phrase object -- 1 of 19 fills a
phase, 7 stay inside one, 4 begin where a phase begins -- so nothing here aligns a device to the
phrase tiling.
"""
from dataclasses import dataclass

from theory.root_motion import LINK_CLASSES

_ALTERNATING: int = 2     # a period-2 run alternates exactly two link classes


@dataclass(frozen=True)
class DeviceShape:
    """One device with no home: the two classes it alternates, its length in bars, and the bar
    OFFSETS of its chords from its own first bar. A bar of the device that carries no offset holds
    the chord before it."""
    classes: tuple[str, ...]
    bars:    int
    offsets: tuple[int, ...]

    def __post_init__(self) -> None:
        assert len(self.classes) == _ALTERNATING and all(name in LINK_CLASSES for name in self.classes), (
            f"a period-2 run alternates {_ALTERNATING} root-motion classes from {LINK_CLASSES}, "
            f"got {self.classes}")
        assert self.classes[0] != self.classes[1], (
            f"a period-2 run alternates two DIFFERENT classes, got {self.classes}")
        assert type(self.bars) is int and self.bars >= _ALTERNATING, (
            f"a device spanning {self.bars!r} bars is not a chain of chords")
        assert len(self.offsets) >= _ALTERNATING and self.offsets[0] == 0, (
            f"a device's chords start at its own first bar, got offsets {self.offsets}")
        assert self.offsets[-1] == self.bars - 1, (
            f"a device of {self.bars} bars must reach offset {self.bars - 1}, got {self.offsets}")
        assert all(a < b for a, b in zip(self.offsets, self.offsets[1:])), (
            f"a device holds one chord per bar and they rise, got offsets {self.offsets}")

    @property
    def chords(self) -> int:
        return len(self.offsets)


@dataclass(frozen=True)
class ArchetypeDevices:
    """What one archetype writes: how often a run happens, and the pool a run is drawn from.

    `shapes` is the LAYABLE pool -- a run whose chords do not fall one to a bar is left out, because
    `PlanDevice` holds one chord per bar (S8.11) and such a run waits on the beat-3 clock. The count
    it was filtered from is kept so a reader sees how thin the pool is: `sequential` keeps 9 of 9,
    `spun` 4 of 10."""
    archetype:    str
    bars_per_run: float
    runs:         int
    shapes:       tuple[DeviceShape, ...]

    def __post_init__(self) -> None:
        assert self.bars_per_run > 0, f"{self.archetype}: a run every {self.bars_per_run} bars is not a rate"
        assert self.shapes, (
            f"{self.archetype}: no layable device shape at all, so nothing can walk its harmony; "
            f"the archetype attests {self.runs} run(s) and every one changes chord inside a bar")
        assert len(self.shapes) <= self.runs, (
            f"{self.archetype}: {len(self.shapes)} layable shapes out of {self.runs} runs measured")

    def fitting(self, *, bars: int) -> tuple[DeviceShape, ...]:
        """The shapes short enough to lie inside a span of `bars` bars."""
        return tuple(shape for shape in self.shapes if shape.bars <= bars)
