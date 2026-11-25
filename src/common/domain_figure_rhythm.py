"""The figure's sectional-rhythm grammar (planner.figure_rhythm_sections): a vocabulary of one-beat rhythm
patterns a spun cell is restated in, section by section, loaded from
`data/grammars/device_schedule/figure_rhythms/<name>.yaml` (planner.figure_rhythm_load)."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class FigureRhythmTreatment:
    """One treatment: *beats* maps a beat length to the note values filling it; None = the cell as drawn."""
    name: str
    weight: int
    beats: "dict[Fraction, tuple[Fraction, ...]] | None"

    def __post_init__(self) -> None:
        assert self.weight > 0, f"figure rhythm treatment {self.name!r}: weight {self.weight} must be positive"
        for beat, values in (self.beats or {}).items():
            assert values and sum(values, Fraction(0)) == beat, (
                f"figure rhythm treatment {self.name!r}: the {beat} pattern {[str(v) for v in values]} must fill "
                f"its beat exactly")


@dataclass(frozen=True)
class FigureRhythmGrammar:
    """The sectioning rule and the treatment vocabulary (in file order, which the weighted draw reads)."""
    name: str
    min_section_bars: int
    opening: str
    treatments: tuple[FigureRhythmTreatment, ...]

    def __post_init__(self) -> None:
        names = [t.name for t in self.treatments]
        assert self.min_section_bars >= 1, f"figure rhythm {self.name!r}: min_section_bars must be >= 1"
        assert len(set(names)) == len(names), f"figure rhythm {self.name!r}: repeated treatment in {names}"
        assert self.opening in names, f"figure rhythm {self.name!r}: opening {self.opening!r} is not one of {names}"
        assert len(names) >= 2, f"figure rhythm {self.name!r}: a vocabulary of one treatment cannot change rhythm"

    def treatment(self, name: str) -> FigureRhythmTreatment:
        return next(t for t in self.treatments if t.name == name)
