# lawcheck: M008 a prototype for the ear (analysis tool, operator ruling 2026-08-18): the episode's composition order
"""One planned episode composed as RUNS over a WALK (design_fortspinnung.md S8.13, binding fold S8.13.9): bar by bar a
run is admitted only together with a lawful walk segment under it (R5), depth-first in rank order, failure memoised;
the landing last; then verified once against both neighbours. Returns the episode's notes and its record, or None
(PLAN-EMPTY for this subject)."""
from __future__ import annotations

import time
from collections.abc import Iterator
from dataclasses import dataclass, field
from fractions import Fraction

from common.domain import Note
from weave.weave_alteration import sounded
from weave.weave_note import Placed, to_notes

from walk_bass import (BassNote, as_notes, as_placed, bar_has_leap, checked, half_options, lead_in, pitch_of,
                       reachable, seats)
from walk_frame import HALF, Frame
from walk_laws import added_faults, circles, step_turns
from walk_runs import Run, bar_halves, heard, landings, remember, runs_for

NODE_GUARD: int = 600       # a PROTOTYPE guard, reported: an episode past it keeps the weave's notes (never a design limit)
STATE_NOTES: int = 5        # the walk's last notes every law reads (a half bar and its seat: S8.13.3's DP state)


def state_key(fr: Frame, line: list[BassNote]) -> tuple:
    """The DP STATE (S8.13.3, R4): everything a later law reads -- the last half bar's notes and seat, and the current
    bar's first seat (GS2), step-step turns and circles (N1, the contour law), and whether it has its leap (N3). Two
    paths in one state have the same future, so a dead end is explored once (the memo is the DP's)."""
    if not line:
        return ()
    u = int((line[-1].onset - (fr.ep.start_bar - 1) * fr.bar) // fr.bar)
    in_bar = [n for n in line if int((n.onset - (fr.ep.start_bar - 1) * fr.bar) // fr.bar) == u]
    pos = [n.pos for n in line]
    first = len(line) - len(in_bar)
    turns = sum(1 for i in step_turns(pos) if i >= first)
    circ = sum(1 for i in circles([n.pitch for n in line]) if i >= first)
    leap = any(abs(b.pos - a.pos) >= 3 for a, b in zip(line[max(0, first - 1):], line[first:]))
    return (tuple(n.pitch for n in line[-STATE_NOTES:]), in_bar[0].pitch if in_bar else None, turns, circ, leap)


@dataclass  # L022-exempt: the search outcome is filled in as the episode composes (an accumulator)
class Outcome:
    notes: list[Note] = field(default_factory=list)
    runs: list[Run] = field(default_factory=list)
    bass: list[BassNote] = field(default_factory=list)
    nodes: int = 0
    seconds: float = 0.0
    verify: frozenset = frozenset()
    spelling_moved: bool = False
    status: str = ""


class _Search:
    def __init__(self, fr: Frame, memory: dict) -> None:
        self.fr, self.memory, self.nodes, self.failed = fr, memory, 0, set()
        self.reach: dict[int, set[int]] = {}
        self.prev_bass = self._prev_bass()

    def _prev_bass(self) -> list[BassNote]:
        """The foundation's last note before the episode, as the line's context (the join law reads it)."""
        fr = self.fr
        prior = [n for n in fr.before if n.voice == fr.foundation]
        if not prior:
            return []
        n = max(prior, key=lambda m: m.onset)
        pos = next((p for p in range(0, 75) if pitch_of(fr, p, n.onset) == n.pitch), None)
        return [] if pos is None else [BassNote(pos, n.pitch, n.onset, n.duration)]

    def walk_bar(self, u: int, uppers_placed: list[Placed], bass: list[BassNote], seat: int | None,
                 lap: tuple | None) -> Iterator[tuple[list[BassNote], int | None]]:
        """Every lawful walk through bar u in rank order: (the line so far, the pending next seat)."""
        fr = self.fr
        uppers = heard(fr, uppers_placed)
        ks = [k for k in bar_halves(fr, u) if fr.halves[k] >= fr.free_at[fr.foundation] or seat is not None]
        if not ks:
            yield bass, seat
            return
        self.path = hash(tuple(sorted((p.onset, p.voice, p.pitch) for p in uppers_placed)))
        yield from self._halves(ks, 0, uppers_placed, uppers, bass, seat, lap, u)

    def _halves(self, ks, i, uppers_placed, uppers, bass, seat, lap, u) -> Iterator[tuple[list[BassNote], int | None]]:
        fr = self.fr
        if i == len(ks):
            if bar_has_leap(fr, self.prev_bass + bass, u) or len(ks) < 2:
                yield bass, seat
            return
        k = ks[i]
        last = k == len(fr.halves) - 1
        starts = [(seat, [])] if seat is not None else \
            [(pos, li) for _m, pos in seats(fr, k, uppers) if pos in self.reach.get(k, set())
             for li in lead_in(fr, k, pos)]
        for s, li in starts:
            line = bass + li
            first = self.prev_bass[-1].pitch if self.prev_bass else pitch_of(fr, s, fr.halves[k])
            for rank, notes, nxt in half_options(fr, k, self.prev_bass + line, s, uppers, last, lap if i == 1 else None,
                                                 reach=self.reach, first_pitch=first):
                self.nodes += 1
                if self.nodes > NODE_GUARD:
                    return
                memo = (k, nxt, self.path) + state_key(fr, self.prev_bass + line + notes)
                if memo in self.failed:
                    continue
                if not checked(fr, self.prev_bass + line, notes, uppers_placed, uppers):
                    continue
                offs = tuple(n.pos - notes[0].pos for n in notes[1:4])
                found = False
                for out in self._halves(ks, i + 1, uppers_placed, uppers, line + notes, nxt, offs, u):
                    found = True
                    yield out
                if not found:
                    self.failed.add(memo)

    def upper_plans(self, u: int, uppers: list[Placed], prev: Run | None, runs: list[Run]
                    ) -> Iterator[tuple[list[Placed], list[Run]]]:
        """The upper parts' complete plans (runs, then the landing) in rank order, time-lexicographic (S8.13.1: the
        runs and the landing are fixed before the walk). An upper dead end is found here, once, never under a walk."""
        fr = self.fr
        if u == fr.ep.bars - 1:
            for landing in landings(fr, prev, uppers):
                yield uppers + landing, runs
            return
        last_pitch = dict(fr.last_pitch)
        for p in sorted(uppers, key=lambda p: p.onset):
            last_pitch[p.voice] = p.pitch
        for run in runs_for(fr, u, uppers, prev.spec if prev else None, self.memory, last_pitch):
            yield from self.upper_plans(u + 1, uppers + list(run.placed), run, runs + [run])

    def walk(self, uppers: list[Placed], u: int, bass: list[BassNote], seat: int | None) -> list[BassNote] | None:
        """The top-ranked lawful walk under fixed upper parts, bar by bar (S8.13.3), or None."""
        if u == self.fr.ep.bars:
            return bass
        for line, nxt in self.walk_bar(u, uppers, bass, seat, None):
            got = self.walk(uppers, u + 1, line, nxt)
            if got is not None:
                return got
            if self.nodes > NODE_GUARD:
                return None
        return None

    def bars(self) -> tuple | None:
        """R5: the next upper plan whenever the walk under one fails."""
        for uppers, runs in self.upper_plans(0, [], None, []):
            self.nodes += 1                      # each upper plan tried is a node of the guard too
            if self.nodes > NODE_GUARD:
                return None
            self.reach = reachable(self.fr, heard(self.fr, uppers))
            walking = [k for k, t in enumerate(self.fr.halves) if t >= self.fr.free_at[self.fr.foundation]]
            if any(not self.reach.get(k) for k in walking):
                continue
            line = self.walk(uppers, 0, [], None)
            if line is not None:
                return uppers, line, runs
            if self.nodes > NODE_GUARD:
                return None
        return None


def compose_episode(fr: Frame, memory: dict, episode: int) -> Outcome:
    t0 = time.time()
    assert fr.ep.bars >= 2, f"episode bar {fr.ep.start_bar}: one bar -- no run before its landing (S8.13.1)"
    search = _Search(fr, memory)
    got = search.bars()
    out = Outcome(nodes=search.nodes, seconds=time.time() - t0)
    if got is None:
        out.status = "GUARD" if search.nodes > NODE_GUARD else "EMPTY"
        return out
    uppers, bass, runs = got
    for run in runs:
        remember(memory, run, fr, episode)
    walk = as_placed(fr, bass)
    heard_all = sounded(block=uppers + walk, grid=fr.plan.harmonic_grid)
    out.spelling_moved = [p.pitch for p in heard_all if p.role == "walk"] != [n.pitch for n in bass]
    out.notes = to_notes(heard_all, fr.cx.key)
    out.verify = added_faults(fr, out.notes, fr.before + fr.after)
    out.runs, out.bass = runs, bass
    out.status = "OK" if not out.verify and not out.spelling_moved else "VERIFY"
    return out


def splice(notes: list[Note], fr: Frame, episode_notes: list[Note]) -> list[Note]:
    """The surface with [start, end) replaced: every note the woven surface STARTS inside the episode goes; a part's
    earlier material stands whole (each part begins where its own previous material ends)."""
    kept = [n for n in notes if not fr.start <= n.onset < fr.end]
    return sorted(kept + episode_notes, key=lambda n: (n.onset, n.voice, n.pitch))
