"""The SEQUENCE section of an Adagio (docs/Tier3_Design/toccata.md S6q.2): one MODEL bar carried through a path of
local keys, the hands exchanged at a turn.

`SequenceRow` is a mined witness (`data/mined/toccata/seq.yaml`, `tools/mine_toccata_sequences.py`): the path's
start degree and steps, its groups of links by LAYOUT (plain, exchanged) and one `SequenceModel` per layout -- the
model's lines in register order (highest first), each line's attacks as `(position, raise)` notes in the link's key,
and how many join attacks the figure drops. `SequencePlan` is the body's plan, planned once at plan time
(`planner.sequence_plan`) and emitted span by span (`realizer.realize_sequence`): one line per part, the links' keys
and layouts, each line a sequence of notes in time order (a two-note attack is two notes at one onset).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain_chordal import Line

Stack = tuple[tuple[int, int], ...]     # the notes struck at one onset: (diatonic position, raise 0|1) each


@dataclass(frozen=True)
class SequenceLine:
    onsets: tuple[Fraction, ...]        # inside the bar, ascending, in whole notes
    values: tuple[Fraction, ...]        # each attack's note value, inside its gap to the next attack
    stacks: tuple[Stack, ...]           # one an onset, each non-empty

    def __post_init__(self) -> None:
        assert len(self.onsets) == len(self.stacks) == len(self.values) and self.stacks and all(self.stacks), (
            f"sequence line: {len(self.onsets)} onsets against {len(self.values)} values and {len(self.stacks)} "
            f"stacks, every stack a note or more")
        assert all(a < b for a, b in zip(self.onsets, self.onsets[1:])), f"sequence line onsets ascend: {self.onsets}"
        assert all(v > 0 and o + v <= (self.onsets[i + 1] if i + 1 < len(self.onsets) else max(self.onsets) + v)
                   for i, (o, v) in enumerate(zip(self.onsets, self.values))), (
            f"sequence line: a value runs into the next attack: {self.onsets} {self.values}")


@dataclass(frozen=True)
class SequenceModel:
    bar: int                            # the witness bar read
    key: str                            # its link's key, e.g. "G#m"
    lines: tuple[SequenceLine, ...]     # register order, highest first attack first
    join: int                           # the figure's attacks in the bar's last 16th, dropped: the next link's

    @property
    def figure(self) -> int:
        """The line carrying the figure: the busiest."""
        return max(range(len(self.lines)), key=lambda i: len(self.lines[i].onsets))


@dataclass(frozen=True)
class SequenceRow:
    work: str
    metre: tuple[int, int]
    key: str                            # the home key the degrees are read in
    bars: tuple[int, int]
    start_degree: int                   # the first link's tonic, a degree of the home key
    steps: tuple[int, ...]              # each link's move to the next, in degrees, signed
    groups: tuple[tuple[str, int], ...]  # (layout, links) in order
    models: dict[str, SequenceModel]    # by layout


@dataclass(frozen=True)
class SequencePlan:
    witness: str
    start_bar: int                      # the first link's bar
    keys: tuple[str, ...]               # one a link
    layouts: tuple[str, ...]            # one a link
    lines: dict[int, Line]              # every part's notes; a silent part has an empty line

    def __post_init__(self) -> None:
        assert self.keys and len(self.keys) == len(self.layouts), (
            f"sequence plan {self.witness}: {len(self.keys)} keys against {len(self.layouts)} layouts")
        for part, line in self.lines.items():
            assert all(d > 0 for _o, d, _m in line) and all(a[0] <= b[0] for a, b in zip(line, line[1:])), (
                f"sequence plan {self.witness}: part {part}'s notes must be positive and in time order")

    def notes_in(self, *, start: Fraction, end: Fraction) -> dict[int, Line]:
        """Every part's notes attacked inside [start, end): a span's share."""
        return {p: tuple(n for n in line if start <= n[0] < end) for p, line in self.lines.items()}

    def last(self, part: int) -> int:
        """The part's last pitch: the approach and the close seat toward it."""
        assert self.lines[part], f"sequence plan {self.witness}: part {part} sounds nothing, so it has no last pitch"
        return self.lines[part][-1][2]
