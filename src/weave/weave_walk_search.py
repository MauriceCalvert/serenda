# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The WALK under fixed upper parts (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13.3 "the DP", S8.13.9
R5, S8.13.18): bar by bar, half bar by half bar, BRANCH AND BOUND in the order of ``weave_walk_half`` -- each half bar's
candidates by (estimated cost, preferences, rank), each read WITH ITS ARRIVAL (``weave_walk_step.checked``, S8.13.16
F2: never the walk-so-far's end read as the end of the line) for its true cost or a HARD refusal. A walk SCORES (cost,
preference breaches), lexicographic (his rulings S8.13.17: costs first, preferences ranked below them); a path whose
score reaches the best complete walk's is cut; a walk that adds nothing to its starting score ends the search at once.
Only HARD-dead states are memoised -- a subtree explored with no lawful completion and nothing cut (critique C4) -- on
(half bar, next seat, the upper plan, the DP state). The LEAD-IN (the partial half bar before the first seat) is new
material of its first half bar, checked with it -- never history (S8.13.15); a (seat, lead-in) whose joins from the
foundation's last note are unlawful yields nothing under any plan and is never enumerated (``weave_walk_start``,
S8.13.20 C5), so a walk that cannot start returns at once, no node spent, nothing cut. Each half-bar candidate drawn spends one
node of the episode's ``SearchBudget``; out of budget the best complete walk found stands (his ruling 2026-10-07).

The PREFIX CHECK of the backjump (``stop`` a bar, ``weave_walk_plans``) asks only whether a lawful walk through bar
``stop`` exists: it stops at its first, the spelling unread (later runs could re-spell).
"""
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field

from common.domain import Note
from weave.weave_note import Placed
from weave.weave_run_place import heard
from weave.weave_run_window import bar_halves
from weave.weave_search_budget import SearchBudget
from weave.weave_walk_frame import Frame
from weave.weave_walk_half import arrival, half_options
from weave.weave_walk_seat import BassNote, pitch_of
from weave.weave_walk_spell import Raised, raised_runs
from weave.weave_walk_start import Start, lawful_starts
from weave.weave_walk_step import NEVER, Score, prev_bass, scored, state_key

Walked = tuple[list[BassNote], int | None, Score]   # the line so far, the pending next seat, its score


@dataclass  # L022-exempt: one episode's walk search -- its node budget, memo, bound and best, local to it
class WalkSearch:
    """The full walk (through the episode's end) or the backjump's prefix check (module docstring). ``deepest`` is the
    last half bar the search entered; ``accept`` a complete walk's last hard test (his R23, ``weave_walk_plans``)."""
    fr: Frame
    budget: SearchBudget
    reach: dict[int, set[int]] = field(default_factory=dict)
    stop: int | None = None
    accept: Callable[[list[BassNote]], bool] | None = None
    failed: set[tuple] = field(default_factory=set)
    path: int = 0
    deepest: int = -1
    cuts: int = 0
    bound: Score = NEVER
    best: tuple[Score, list[BassNote]] | None = None
    done: bool = False
    floor: Score = (0, 0)
    before: list[BassNote] = field(default_factory=list)
    opening: dict[int, list[Start]] = field(default_factory=dict)
    raised: Raised | None = None

    def __post_init__(self) -> None:
        self.before = prev_bass(self.fr)

    def _starts(self, k: int, uppers: list[Note]) -> list[Start]:
        """Half bar *k*'s lawful starts under the plan's *uppers* (``weave_walk_start``, S8.13.20 C5, C5b), once per plan."""
        if k not in self.opening:
            self.opening[k] = lawful_starts(self.fr, k, self.before, uppers)
        return self.opening[k]

    def walk(self, runs: list[Placed], start: Score = (0, 0), bound: Score = NEVER) -> tuple[Score, list[BassNote]] | None:
        """The best walk under the fixed *runs* scoring below *bound* from *start* (the plan's own score), or None."""
        self.best, self.bound, self.floor, self.done, self.deepest, self.opening = None, bound, start, False, -1, {}
        self.raised = raised_runs(self.fr, runs)     # this plan's runs' per-line raises (S8.13.20 C6)
        self._walk(runs, 0, [], None, start)
        return self.best

    def _walk(self, runs: list[Placed], u: int, bass: list[BassNote], seat: int | None, score: Score) -> None:
        if u == (self.fr.ep.bars if self.stop is None else self.stop + 1):
            self._complete(bass, score)
            return
        for line, nxt, got in self._bar(u, runs, bass, seat, score):
            self._walk(runs, u + 1, line, nxt, got)
            if self.done:
                return

    def _complete(self, line: list[BassNote], score: Score) -> None:
        if score >= self.bound or self.accept is not None and not self.accept(line):
            return
        self.best, self.bound = (score, line), score
        self.done = self.stop is not None or score == self.floor

    def _bar(self, u: int, runs: list[Placed], bass: list[BassNote], seat: int | None, score: Score) -> Iterator[Walked]:
        fr = self.fr
        ks: list[int] = [k for k in bar_halves(fr, u) if fr.halves[k] >= fr.free_at[fr.foundation] or seat is not None]
        if not ks:
            yield bass, seat, score
            return
        self.path = hash(tuple(sorted((p.onset, p.voice, p.pitch) for p in runs)))
        yield from self._halves(ks, 0, runs, heard(fr, runs), bass, seat, None, score)

    def _halves(self, ks: list[int], i: int, runs: list[Placed], uppers: list[Note], bass: list[BassNote],
                seat: int | None, lap: tuple | None, score: Score) -> Iterator[Walked]:
        fr = self.fr
        if i == len(ks):
            yield bass, seat, score
            return
        k: int = ks[i]
        self.deepest = max(self.deepest, k)
        starts = [(seat, [])] if seat is not None else [(pos, li) for pos, li in self._starts(k, uppers)
                                                        if pos in self.reach.get(k, set())]
        for s, li in starts:
            line: list[BassNote] = bass + li
            first: int = self.before[-1].pitch if self.before else pitch_of(fr, s, fr.halves[k])
            for _key, notes, nxt, own, prefs in half_options(fr, k, self.before + bass, s, uppers,
                                                             lap if i == 1 else None, self.reach, first, lead=li,
                                                             pending=seat is not None):
                if self.done or self.budget.spent():
                    self.done = True
                    return
                memo: tuple = (k, nxt, self.path) + state_key(self.before + line + notes)
                got, cut = (None, False) if memo in self.failed else scored(
                    fr, self.before + bass, li + notes, arrival(fr, k, nxt), runs, uppers,
                    (score[0] + own, score[1] + prefs), self.bound, spell=self.stop is None, raised=self.raised)
                self.cuts += cut
                if got is None:
                    continue
                offs = tuple(n.pos - notes[0].pos for n in notes[1:4])
                found, cuts = False, self.cuts
                for out in self._halves(ks, i + 1, runs, uppers, line + notes, nxt, offs, got):
                    found = True
                    yield out
                    if self.done:
                        return
                if not found and self.cuts == cuts and not self.done:
                    self.failed.add(memo)
