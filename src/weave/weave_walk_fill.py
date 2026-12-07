# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The WALKING-BASS EPISODES of a woven body (docs/Tier3_Design/fortspinnung/design_fortspinnung.md S8.13, approved by his ear
S8.13.14): on a plan whose genre names an ``episode_idiom:`` population (``FormalPlan.episode_idiom``), every PLANNED episode is
refilled, in plan order, once the weave has placed the entries and interior cadences and the rest pass has breathed
the surface -- two run parts playing sequenced runs of the certified complex over a constructed walking bass, with a
composed landing, replacing the march there. Each episode is framed on the surface as it then stands (an earlier
walked episode is its context), and the piece's run memory carries from episode to episode.

The splice: every MARCH note the woven surface starts inside the episode [start, end) goes; everything else stands
whole -- a part's earlier material, and planned material sounding on into the episode (a stretto follower's tail,
``weaver_search_steps.overhang``), which the episode composes around as fixed context (each part begins where its own
material ends). The ear-approved prototype replaced every note starting there, the follower's tail included (fugue4
C 1 bar 19, found porting it, S8.13.15).

Each episode is composed by CONSTRUCTION (``weave_ep_episode``, S8.14: the walk and the uppers by two exact dynamic
programs, no budget; S8.13's budgeted search is deleted). An episode with no lawful walk and
uppers is PLAN-EMPTY: the whole fill refuses (None), and ``weave_realise.realise_notes`` asserts it as a defect of
the facts the executor read -- the subject was certified before the weave (``driver_weave.plannable``), so no other
subject is substituted (plan_execute.md S7.3.1). No episode keeps the march (fallbacks are illegal, operator
2026-10-05).
"""
import logging
from dataclasses import dataclass
from fractions import Fraction

from common.domain import FormalPlan, Note
from common.domain_realisation import MarchOwner
from weave.weave_complex import WeaveComplex
from weave.weave_note import Placed, to_notes
from weave.weave_run_rank import RunMemory
from weave.weave_ep_episode import EpisodeFill, compose_episode
from weave.weave_walk_frame import episode_window
from weave.weave_walk_frame_build import frame_for

_logger: logging.Logger = logging.getLogger(__name__)
Window = tuple[Fraction, Fraction]


@dataclass(frozen=True)
class WalkFill:
    """The walked surface, the (part, onset) of every march note it replaced, each episode's window and its notes as
    drawn (the record's spelling rows)."""
    surface: tuple[Placed, ...]
    replaced: frozenset[tuple[int, Fraction]]
    windows: tuple[Window, ...]
    drawn: tuple[tuple[Placed, ...], ...]


def replaced_march(p: Placed, window: Window) -> bool:
    """*p* is a march note starting inside *window*: the notes an episode replaces."""
    return isinstance(p.owner, MarchOwner) and window[0] <= p.onset < window[1]


def _composed(plan: FormalPlan, index: int, cx: WeaveComplex, notes: list[Note], spans: tuple[Window, ...],
              memory: RunMemory) -> EpisodeFill | None:
    """Episode *index* composed on its planned MATERIAL first (``EpisodeSpec.material``, toccata_implement.md S4c
    item 6), then on the plain complex -- a ranked pair, as a varied statement is (``weaver_station``)."""
    for varied in ((True, False) if plan.episodes[index].material is not None else (False,)):
        fill = compose_episode(frame_for(plan=plan, index=index, home=cx, notes=notes, spans=spans, varied=varied),
                               memory)
        if fill is not None:
            _logger.info("weave: episode %d walked on its %s material", index, "varied" if varied else "plain")
            return fill
    return None


def walk_episodes(*, cx: WeaveComplex, plan: FormalPlan, surface: list[Placed], spans: tuple[Window, ...],
                  close: tuple[Note, ...] = ()) -> WalkFill | None:
    """Every planned episode of *plan* walked over the rested *surface* (module docstring), or None (PLAN-EMPTY). The
    final cadence's notes (*close*) are context only: the last episode's aim and its next span."""
    memory = RunMemory()
    bar = Fraction(cx.metre[0], cx.metre[1])
    replaced: set[tuple[int, Fraction]] = set()
    windows: list[Window] = []
    drawn: list[tuple[Placed, ...]] = []
    for index, ep in enumerate(plan.episodes):
        window: Window = episode_window(ep, bar)
        kept: list[Placed] = [p for p in surface if not replaced_march(p, window)]
        fill: EpisodeFill | None = _composed(plan, index, cx, to_notes(kept, cx.key) + list(close), spans, memory)
        if fill is None:
            _logger.info("weave: walking-bass episode bar %d x%d (%s) is PLAN-EMPTY for this subject -- refused",
                         ep.start_bar, ep.bars, ep.from_key)
            return None
        _logger.info("weave: %s", fill.trace)
        replaced |= {(p.voice, p.onset) for p in surface if replaced_march(p, window)}
        surface = sorted(kept + list(fill.sounded), key=lambda p: (p.onset, p.voice, p.pitch))
        memory = fill.memory
        windows.append(window)
        drawn.append(fill.drawn)
    return WalkFill(surface=tuple(surface), replaced=frozenset(replaced), windows=tuple(windows), drawn=tuple(drawn))
