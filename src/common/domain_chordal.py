"""The CHORDAL BODY of an Adagio (docs/Tier3_Design/toccata.md S6h.3): four parts struck together, every part a voice,
the top passing where it moves a third and any part but the bass suspending (Bach's durezze).

`ChordalStrike` is one struck chord: its time, its bass, and whether it opens a harmony slot (a suspension falls only
there). `ChordalPlan` is the whole body's plan, planned once across every key area at plan time
(`planner.chordal_search`) and emitted span by span (`realizer.realize_chordal`): one line per part, the bass included,
each a sequence of non-overlapping notes (D008), and the suspensions it holds, for the trace.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction

Line = tuple[tuple[Fraction, Fraction, int], ...]       # (onset, duration, MIDI) in time order


@dataclass(frozen=True)
class ChordalStrike:
    onset: Fraction
    duration: Fraction
    bass: int                   # MIDI
    opens_slot: bool            # the first strike of its harmony slot

    def __post_init__(self) -> None:
        assert self.duration > 0, f"strike at {self.onset}: duration {self.duration} must be positive"


@dataclass(frozen=True)
class Suspension:
    onset: Fraction             # the strike it is held over
    part: int
    held: int                   # MIDI: the prepared note, dissonant here
    resolution: int             # MIDI: a step below, a tone of the new chord


@dataclass(frozen=True)
class ChordalPlan:
    witness: str                # the adagio_body row drawn
    strikes: tuple[ChordalStrike, ...]
    lines: dict[int, Line]      # every part's notes, the bass's included
    suspensions: tuple[Suspension, ...]
    cost: int                   # the warnings and rarities the plan pays (toccata.md S6f), traced
    tried: int                  # the choices the search priced (`planner.chordal_search`: no budget, no greedy), traced
    fallbacks: tuple[int, ...]  # the strikes (0-based) whose cell fell back to the chord held (S6i.4 item 5, S6l.8)
    # A part's notes struck WITH its line at one of its onsets, for as long: the arioso's bass in octaves at its arrivals
    # (toccata/toccata_implement.md S4f item 5, `planner.arioso_struck`) and the organ's antiphonal manual grips.
    struck: dict[int, Line] = field(default_factory=dict)
    yielded: tuple[int, ...] = ()  # strikes (0-based) whose cell gave way to its kind's next (toccata_implement S4k.2)

    def __post_init__(self) -> None:
        assert self.strikes and all(a.onset + a.duration <= b.onset for a, b in zip(self.strikes, self.strikes[1:])), (
            f"chordal plan {self.witness}: strikes must exist and never overlap")
        for part, line in self.lines.items():
            assert line and all(d > 0 for _o, d, _m in line) and all(
                a[0] + a[1] <= b[0] for a, b in zip(line, line[1:])), (
                f"chordal plan {self.witness}: part {part}'s notes must be positive and never overlap (D008)")
        for part, extra in self.struck.items():
            assert all((o, d) in {(n[0], n[1]) for n in self.lines.get(part, ())} for o, d, _m in extra), (
                f"chordal plan {self.witness}: part {part}'s struck notes must sound with one of its own notes")

    def struck_in(self, *, start: Fraction, end: Fraction) -> dict[int, Line]:
        """Every part's struck notes attacked inside [start, end)."""
        return {p: tuple(n for n in line if start <= n[0] < end) for p, line in self.struck.items()}

    def notes_in(self, *, start: Fraction, end: Fraction) -> dict[int, Line]:
        """Every part's notes attacked inside [start, end): a span's share (a tied note belongs to its attack's span)."""
        return {p: tuple(n for n in line if start <= n[0] < end) for p, line in self.lines.items()}

    def last(self, part: int) -> int:
        """The part's last pitch: the close seats toward it."""
        return self.lines[part][-1][2]
