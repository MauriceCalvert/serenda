# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""One planned episode by CONSTRUCTION (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.14): pass 0 (the run
nodes and their bitsets, ``weave_ep_sets``), pass 1 (the walk, ``weave_ep_walk``), pass 2 (the uppers,
``weave_ep_uppers``), and the VERIFY, which reads each complete candidate once with both neighbours (S8.13.5):
- a walk is offered only when its own line carries no LITERAL REPEAT with the foundation's notes before it (the hard
  rule ``checker.repetition.find_loops`` reads; the one path-global law of the walk alone);
- an upper path is ACCEPTED when the whole episode, spelled as the plan sounds it, moves no walk note and no run note
  (R3, ``weave_walk_step.unmoved``) and adds no HARD fault (``weave_walk_faults``) -- the first accepted is the
  episode. Its COSTS are traced, never asserted.
Walks come best-first, and under each the uppers best-first, so the episode is the best walk that admits lawful
uppers, with its best lawful uppers. None where no walk admits any: PLAN-EMPTY, which ``weave_realise.realise_notes``
asserts (no subject is substituted). The trace states the walk's vector, the uppers' terms, the costs the verify reads, and how many walks and upper paths were
tried. The node budget is gone: nothing here counts toward a stop.
"""
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, replace

from checker.repetition import find_loops
from common.domain import Note
from common.domain_realisation import EpisodeOwner
from weave.weave_alteration import sounded
from weave.weave_ep_content import Content
from weave.weave_ep_nodes import Node
from weave.weave_ep_pack import unpack
from weave.weave_ep_trans import BAR_QUAVERS, bar_code
from weave.weave_ep_sets import Sets, episode_sets
from weave.weave_ep_upper_paths import paths as upper_paths
from weave.weave_ep_uppers import uppers
from weave.weave_ep_walk import forward
from weave.weave_ep_walk_paths import paths as walk_paths
from weave.weave_note import Placed, to_notes
from weave.weave_run_place import heard as heard_runs
from weave.weave_run_rank import RunMemory, remember
from weave.weave_walk_faults import any_hard, cost_of
from weave.weave_walk_frame import Frame
from weave.weave_walk_seat import BassNote, as_notes
from weave.weave_walk_step import as_placed, prev_bass, unmoved


@dataclass(frozen=True)
class EpisodeFill:
    drawn: tuple[Placed, ...]       # runs, landing and walk as drawn, before the slots' raises
    sounded: tuple[Placed, ...]     # as the plan sounds them
    memory: RunMemory               # the piece's memory with this episode's runs and walk heard
    trace: str
    score: tuple[int, int] = (0, 0)     # (cost, preference breaches) as the verify and the walk read them


def _own(fr: Frame):
    """The walk's own cost against the planned material sounding into the episode, per content (pass 1's *own*)."""
    planned: list[Note] = [n for n in fr.before if n.voice != fr.foundation and n.onset + n.duration > fr.start]

    def own(c: Content) -> int:
        lo, hi = (c.lead + c.notes)[0].onset, fr.halves[c.k] + fr.half
        ctx: list[Note] = [n for n in planned if n.onset < hi and n.onset + n.duration > lo]
        return cost_of(fr.reader.added(as_notes(fr, list(c.lead + c.notes)), ctx)) if ctx else 0
    return own


def _loops(fr: Frame, notes: Sequence[Note]) -> set:
    return {(w.start_bar, w.end_bar, w.period_events)
            for w in find_loops(by_voice={fr.foundation: list(notes)}, metre=fr.cx.metre, hard=True, open_strings=None)}


def walk_lawful(fr: Frame, walk: Sequence[BassNote]) -> bool:
    """The walk's line, with the foundation's notes before it, adds no literal repeat."""
    before: list[Note] = sorted((n for n in fr.before if n.voice == fr.foundation and n.onset < fr.start),
                                key=lambda n: n.onset)
    return not _loops(fr, before + as_notes(fr, walk)) - _loops(fr, before)


def admitted(fr: Frame, sets: Sets, walk: Sequence[Content]) -> list[list[Node]]:
    """Per bar, the nodes every walk content of the bar admits (all of them where none sounds there)."""
    out: list[list[Node]] = []
    for u, bb in enumerate(sets.bars):
        bits: int = bb.full
        for c in walk:
            bits &= sets.of(c).get(u, (bb.full,))[0]
        out.append([n for i, n in enumerate(bb.nodes) if bits >> i & 1])
    return out


def _accept(fr: Frame, bass: list[BassNote], found: dict):
    def accept(path: list[Node]) -> bool:
        runs: list[Placed] = [p for n in path for p in n.placed]
        heard: list[Placed] = sounded(block=runs + as_placed(fr, bass), grid=fr.plan.harmonic_grid)
        if not unmoved(fr, runs, bass, heard_runs(fr, runs)):
            return False
        faults = fr.reader.added(to_notes(heard, fr.cx.key), list(fr.before) + list(fr.after))
        found["tried"] = found.get("tried", 0) + 1
        if any_hard(faults):
            return False
        found.update(heard=heard, runs=runs, faults=faults)
        return True
    return accept


def compose_episode(fr: Frame, memory: RunMemory) -> EpisodeFill | None:
    """The episode by construction (module docstring), or None (PLAN-EMPTY)."""
    before: list[BassNote] = prev_bass(fr)
    f: int = fr.foundation
    pitch: int = before[-1].pitch if before else fr.last_pitch.get(f, fr.cx.centres[f])
    sets: Sets = episode_sets(fr, memory, before)
    walks: int = 0
    for vec, walk in walk_paths(fr, sets, forward(fr, sets, _own(fr), before, pitch)):
        bass: list[BassNote] = [n for c in walk for n in c.lead + c.notes]
        walks += 1
        if not walk_lawful(fr, bass):
            continue
        found: dict = {}
        up = uppers(fr, as_notes(fr, bass), admitted(fr, sets, walk))
        best = None if up is None else next(upper_paths(up, _accept(fr, bass, found)), None)
        if best is not None:
            return _fill(fr, _walked(fr, memory, walk), vec, best, bass, found, walks)
    return None


def _walked(fr: Frame, memory: RunMemory, walk: Sequence[Content]) -> RunMemory:
    """*memory* with the walk's full bars heard (S8.14.12)."""
    bars = {bar_code([n.pitch for n in p.notes + c.notes]) for p, c in zip(walk, walk[1:])
            if fr.bar_index(fr.halves[p.k]) == fr.bar_index(fr.halves[c.k]) and len(p.notes + c.notes) == BAR_QUAVERS}
    return replace(memory, walked=memory.walked | frozenset(bars))


def _fill(fr: Frame, memory: RunMemory, vec, best, bass: list[BassNote], found: dict, walks: int) -> EpisodeFill:
    terms, path = unpack(best[0]), best[1]
    drawn: list[Placed] = [replace(p, owner=EpisodeOwner(index=fr.index)) for p in found["runs"] + as_placed(fr, bass)]
    heard: list[Placed] = [replace(p, owner=EpisodeOwner(index=fr.index)) for p in found["heard"]]
    after: RunMemory = replace(memory, episodes={**memory.episodes, fr.index: tuple(n.spec for n in path)})
    for n in path:
        after = after if n.spec is None else remember(after, fr, n.spec)
    costs = Counter(x[0] for x in sorted(found["faults"], key=lambda x: x[0]))   # a set, read in kind order: the trace never follows hash order
    said = [(str(n.spec.window), n.spec.lines, "inv" if n.spec.inv else "prime", n.spec.level) if n.spec is not None
            else ("land",) + tuple(n.cell[:5]) for n in path]
    trace: str = (f"walk episode bar {fr.ep.start_bar} x{fr.ep.bars} ({fr.ep.from_key}) by construction: runs {said}; "
                  f"walk {len(bass)} notes {tuple(vec)}; uppers {terms}; costs {dict(costs)}; walks tried {walks}, "
                  f"upper paths tried {found.get('tried', 0)}")
    return EpisodeFill(drawn=tuple(drawn), sounded=tuple(heard), memory=after, trace=trace,
                       score=(sum(costs.values()), int(vec[1]) + terms["prefs"]))
