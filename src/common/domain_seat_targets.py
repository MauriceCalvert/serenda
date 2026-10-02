"""SEAT TARGETS (docs/Tier3_Design/nvoice_parts.md S3.3; the parts core's K4): the root-anchor seat target (concert
MIDI) of each part a Form seats, and the lift a principal takes above its runner. A Form fact, never the
formation's: a Form's data names its targets by owner SELECTOR (`constants_texture.OWNER_SELECTORS`, S10.6 item
45), and they resolve to part indices on the piece's formation (`SeatTargetTable.on`). Loaded by
`common.seat_targets_load`; read part by part through `register.span_frame.seat_target`."""
from dataclasses import dataclass

from common.constants_texture import OWNER_SELECTORS
from common.domain_formation import Formation

_MIDI_TOP: int = 127


@dataclass(frozen=True)
class SeatTargets:
    """A Form's seat targets resolved on one formation: part i's target, None where no selector names part i (an
    inner part: its target is its drawn register-frame home, `texture_preset_load.texture_seat_targets`, KB3.6a), and the
    principal lift."""
    name: str
    by_part: tuple[int | None, ...]
    principal_lift: int


@dataclass(frozen=True)
class SeatTargetTable:
    """One seat-target file as written: a target per owner selector, in file order, and the principal lift."""
    name: str
    targets: tuple[tuple[str, int], ...]
    principal_lift: int
    provenance: str

    def __post_init__(self) -> None:
        selectors = [s for s, _m in self.targets]
        assert self.name and self.provenance, f"seat targets {self.name!r}: a file names itself and its provenance"
        assert selectors and len(set(selectors)) == len(selectors) and set(selectors) <= OWNER_SELECTORS, (
            f"seat targets {self.name!r}: the targets are keyed by distinct owner selectors "
            f"{sorted(OWNER_SELECTORS)}, got {selectors}")
        assert all(type(m) is int and 0 <= m <= _MIDI_TOP for _s, m in self.targets), (
            f"seat targets {self.name!r}: every target is a MIDI note 0..{_MIDI_TOP}, got {list(self.targets)}")
        assert type(self.principal_lift) is int and self.principal_lift >= 0, (
            f"seat targets {self.name!r}: principal_lift is a whole number of semitones >= 0, got "
            f"{self.principal_lift!r}")

    def on(self, formation: Formation) -> SeatTargets:
        """The table resolved to *formation*'s parts. Two selectors naming ONE part (a one-part formation's
        first part is its foundation) must agree, or the table is refused on that formation."""
        by_part: dict[int, int] = {}
        for selector, midi in self.targets:
            part: int = formation.select(selector)
            assert by_part.get(part, midi) == midi, (
                f"seat targets {self.name!r} on formation {formation.name!r}: two selectors name part {part} with "
                f"targets {by_part[part]} and {midi}; a Form on this formation needs its own seat targets")
            by_part[part] = midi
        return SeatTargets(name=self.name, by_part=tuple(by_part.get(p) for p in range(len(formation.parts))),
                           principal_lift=self.principal_lift)
