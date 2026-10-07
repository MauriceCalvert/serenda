# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""One planned episode composed as RUNS over a WALK (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13, its binding fold
S8.13.9): the search (``weave_walk_plans``), then VERIFY ONCE against both neighbours. Every kind of the verified list
is a construction law, so a fault here -- or a walk note the engine's spelling moves (R3) -- is a construction defect
and asserts (S8.13.5: re-analyse, never relax). The notes are owned by the episode (``EpisodeOwner``), drawn and as
sounded (the record's spelling row reads the drawn ones). One trace line per episode: each run's window, lines,
inversion, level and whether it is NEW (no cell played before in this piece) or a RETURN; the walk's note count.
"""
from dataclasses import dataclass, replace

from common.domain_realisation import EpisodeOwner
from weave.weave_alteration import sounded
from weave.weave_note import Placed, to_notes
from weave.weave_run_rank import RunMemory, remember
from weave.weave_walk_frame import Frame
from weave.weave_search_budget import SearchBudget
from weave.weave_walk_plans import WALK_NODE_BUDGET, search_episode
from weave.weave_run_place import heard as heard_runs
from weave.weave_walk_step import as_placed, unmoved


@dataclass(frozen=True)
class EpisodeFill:
    drawn: tuple[Placed, ...]       # runs, landing and walk as drawn, before the slots' raises
    sounded: tuple[Placed, ...]     # as the plan sounds them
    memory: RunMemory               # the piece's run memory with this episode's runs played
    trace: str


def _trace(fr: Frame, memory: RunMemory, runs: list, walk: int) -> str:
    said = [(str(r.spec.window), r.spec.lines, "inv" if r.spec.inv else "prime", r.spec.level,
             "RETURN" if any(c in memory.plays for c in r.spec.cells(fr.beat)) else "NEW") for r in runs]
    return f"walk episode bar {fr.ep.start_bar} x{fr.ep.bars} ({fr.ep.from_key}): runs {said}, landing, walk {walk} notes"


def compose_episode(fr: Frame, memory: RunMemory, budget: SearchBudget | None = None) -> EpisodeFill | None:
    """The episode's runs, landing and walk, verified -- or None where its admissible set is empty or the search
    exhausts *budget* (PLAN-EMPTY; by default the stated ``WALK_NODE_BUDGET``)."""
    got = search_episode(fr, memory, budget or SearchBudget(nodes=WALK_NODE_BUDGET))
    if got is None:
        return None
    uppers, bass, runs = got
    drawn: list[Placed] = [replace(p, owner=EpisodeOwner(index=fr.index)) for p in uppers + as_placed(fr, bass)]
    heard: list[Placed] = sounded(block=drawn, grid=fr.plan.harmonic_grid)
    assert unmoved(fr, uppers, bass, heard_runs(fr, uppers)), (
        f"episode bar {fr.ep.start_bar}: the engine's spelling moved a note -- every walk transition is sounded "
        f"and refused if any note moves (S8.13.9 R3), so the walk and the spelling disagree")
    faults = fr.reader.added(to_notes(heard, fr.cx.key), list(fr.before) + list(fr.after))
    assert not faults, (
        f"episode bar {fr.ep.start_bar}: the walked episode adds {sorted(faults, key=str)[:6]} -- every verified kind "
        f"is a law at run admission or in the walk (S8.13.5), so this is a construction defect: re-analyse, never relax")
    after: RunMemory = memory
    for run in runs:
        after = remember(after, fr, run.spec)
    return EpisodeFill(drawn=tuple(drawn), sounded=tuple(heard), memory=after,
                       trace=_trace(fr, memory, runs, len(bass)))
