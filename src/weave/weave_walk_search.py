# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The WALK under fixed upper parts (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.3 "the DP", S8.13.9 R5): bar by
bar, half bar by half bar, depth-first in the rank order of ``weave_walk_half``, each half bar verified WITH ITS
ARRIVAL (``weave_walk_step.checked``, S8.13.16 F2: never the walk-so-far's end read as the end of the line), every failure memoised on (half bar, next seat, the upper plan, the DP state) -- so the
first walk found is exactly the top-ranked lawful walk inside the reachable set, or there is none. The LEAD-IN (the
partial half bar before the first seat) is new material of its first half bar, checked with it -- never history
(S8.13.15: as history its faults were subtracted as context's, fugue4 C 4 bar 23's octaves C6/C2 -> B5/B1). Each half-bar
candidate spends one node of the episode's ``SearchBudget`` (``weave_walk_plans`` states the bound).
"""
from collections.abc import Iterator
from dataclasses import dataclass, field

from common.domain import Note
from weave.weave_note import Placed
from weave.weave_run_place import heard
from weave.weave_run_window import bar_halves
from weave.weave_search_budget import SearchBudget
from weave.weave_walk_frame import Frame
from weave.weave_walk_half import arrival, half_options, lead_in
from weave.weave_walk_laws import bar_has_leap
from weave.weave_walk_seat import BassNote, pitch_of, seats
from weave.weave_walk_step import checked, prev_bass, state_key

Walked = tuple[list[BassNote], int | None]      # the line so far and the pending next seat


@dataclass  # L022-exempt: one episode's walk search -- its node budget, failure memo and reachable set, local to it
class WalkSearch:
    """The full walk (through the episode's end) or the BACKJUMP's check of a run prefix (through bar ``stop``, under
    the prefix's reachable set, the spelling unread: a relaxation, S8.13.16 F1, ``weave_walk_plans``). ``deepest`` is
    the last half bar the search entered -- where a failed walk died."""
    fr: Frame
    budget: SearchBudget
    reach: dict[int, set[int]] = field(default_factory=dict)
    stop: int | None = None
    failed: set[tuple] = field(default_factory=set)
    path: int = 0
    deepest: int = -1
    before: list[BassNote] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.before = prev_bass(self.fr)

    def walk(self, runs: list[Placed], u: int = 0, bass: list[BassNote] | None = None,
             seat: int | None = None) -> list[BassNote] | None:
        """The top-ranked lawful walk from episode bar *u* under the fixed *runs*, or None."""
        if u == (self.fr.ep.bars if self.stop is None else self.stop + 1):
            return bass or []
        for line, nxt in self._bar(u, runs, bass or [], seat):
            got: list[BassNote] | None = self.walk(runs, u + 1, line, nxt)
            if got is not None:
                return got
            if self.budget.nodes < 0:
                return None
        return None

    def _bar(self, u: int, runs: list[Placed], bass: list[BassNote], seat: int | None) -> Iterator[Walked]:
        fr = self.fr
        ks: list[int] = [k for k in bar_halves(fr, u) if fr.halves[k] >= fr.free_at[fr.foundation] or seat is not None]
        if not ks:
            yield bass, seat
            return
        self.path = hash(tuple(sorted((p.onset, p.voice, p.pitch) for p in runs)))
        yield from self._halves(ks, 0, runs, heard(fr, runs), bass, seat, None, u)

    def _halves(self, ks: list[int], i: int, runs: list[Placed], uppers: list[Note], bass: list[BassNote],
                seat: int | None, lap: tuple | None, u: int) -> Iterator[Walked]:
        fr = self.fr
        if i == len(ks):
            if len(ks) < 2 or bar_has_leap(fr, self.before + bass, u):
                yield bass, seat
            return
        k: int = ks[i]
        self.deepest = max(self.deepest, k)
        starts = [(seat, [])] if seat is not None else [
            (pos, li) for _m, pos in seats(fr, k, uppers) if pos in self.reach.get(k, set()) for li in lead_in(fr, k, pos)]
        for s, li in starts:
            line: list[BassNote] = bass + li
            first: int = self.before[-1].pitch if self.before else pitch_of(fr, s, fr.halves[k])
            for _rank, notes, nxt in half_options(fr, k, self.before + bass, s, uppers, lap if i == 1 else None,
                                                  self.reach, first, lead=li):
                if self.budget.spent():
                    return
                memo: tuple = (k, nxt, self.path) + state_key(fr, self.before + line + notes)
                if memo in self.failed or not checked(fr, self.before + bass, li + notes, runs, uppers,
                                                      arrival(fr, k, nxt), spell=self.stop is None):
                    continue
                offs = tuple(n.pos - notes[0].pos for n in notes[1:4])
                found: bool = False
                for out in self._halves(ks, i + 1, runs, uppers, line + notes, nxt, offs, u):
                    found = True
                    yield out
                if not found:
                    self.failed.add(memo)
