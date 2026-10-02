"""The second voice's solve, as data (stage M1w, the design C3's S2-S5): one span's `Problem` and its `Close`, and
the solve's state (`planner.spun_line_skeleton`)."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from planner.spun_line_facts import SpanFacts
from planner.spun_line_memo import Memo
from planner.spun_line_profile import LineProfile
from planner.spun_line_rock import Rock


# A solve state: (position, previous direction -- its sign, times `spun_line_tiers.OCTAVE_MOVE` for an exact-octave
# move --, NCT flag, seam memo positions, class memo, the bass's rock -- `()` for the peer, `spun_line_rock.Rock`).
State = tuple[int, int, int, tuple[int, ...], Memo, Rock]


Layer = dict[State, tuple[int, State | None]]


@dataclass(frozen=True)
class SeamCheck:
    """At a known successor (C3 S3): the other part's note across the seam, the runner's last note before it, and
    the seam memo's (note index, runner pitch) at the grid points one beat and one subdivision before the seam."""
    other_next: int | None
    runner_before: int | None
    grid: tuple[tuple[int, int, bool], ...]


@dataclass(frozen=True)
class Close:
    """How the span closes: *term* its part's next planned note (None: open), *freed* across a breath's release (no
    melodic charge), *seam* the checks at a known or planned successor (`spun_line_planned`)."""
    term: int | None
    freed: bool
    seam: SeamCheck | None
    hand_over: bool = False  # the term is the part's own next RUNNER note (a carrier swap): `leap_cost`'s hand-over


@dataclass(frozen=True)
class Problem:
    """One span's solve: its facts, each onset's candidates and their MIDI pitches, the state-free costs, the first
    onset's admitted positions, the transition rule (None where hard-refused, else (cost, adjacent class member)),
    the onsets whose class member is hard (a carried breath principal's on-beat note), the close, and the rock the
    span opens on (the BASS's, seeded from its last notes before the span: `spun_line_ahead.rock_seed`; the peer's
    `()`, and a bass never `()`)."""
    facts: SpanFacts
    cands: tuple[tuple[int, ...], ...]
    midis: tuple[Mapping[int, int], ...]
    free: tuple[Mapping[int, int], ...]
    lead: tuple[Mapping[int, tuple[int, int, int]], ...]
    first_ok: frozenset[int]
    hard_class: tuple[bool, ...]
    close: Close
    profile: LineProfile
    part: int
    bar: int
    rock: Rock = ()

    def __post_init__(self) -> None:
        assert bool(self.rock) == self.profile.rocks, (
            f"v{self.part}'s span at bar {self.bar}: a rocking family (the drawn bass) carries a rock and every other "
            f"none (rocks={self.profile.rocks}, "
            f"rock={self.rock!r}) -- seed the bass's with `spun_line_ahead.rock_seed`")
