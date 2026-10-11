# Duration convention: whole-note units (Fraction(1,4) = crotchet).
"""His R16 held BY CONSTRUCTION (docs/Tier3_Design/plan_execute.md S4.2, S7.3): the weave's executor keeps every drawn
part's running body median inside its home window (`weave_home_median`, the rule the finished body is read by). Where
the first candidate that passes a station's gate leaves a part's running median outside its window, the executor
prices the next few passing candidates and takes the one that leaves the least drift (`weaver_search._try`); a
station whose first passing candidate drifts nothing is untouched. The phase 2 measurement: three of 24 strict weaves
ended with a part's median one or two semitones under its window, which the search had answered by substituting the
subject after the weave.
"""
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING
from fractions import Fraction

from common.domain import FormalPlan
from common.domain_part_homes import PartHomes
from weave.weave_home_median import home_outliers
from weave.weave_note import Placed
from weave.weave_walk_frame import episode_window

if TYPE_CHECKING:
    from weave.weave_episode_check import EpisodeCheck

_MARGIN: int = 1             # semitones the steer keeps inside each window (`HomeSteer.drift`)


@dataclass(frozen=True)
class HomeSteer:
    """The drawn homes the executor holds, the body's end and the spans R16 does not read (a walked plan's episodes)."""
    homes: PartHomes
    end: Fraction
    exempt: tuple[tuple[Fraction, Fraction], ...]
    walk: "EpisodeCheck | None" = None        # the walking episodes' openings (`weave_episode_check`)

    def drift(self, placed: list[Placed]) -> float:
        """How far, in semitones summed over the drawn parts, *placed*'s running medians lie outside their windows
        narrowed by `_MARGIN` each side: the rest pass's clips and the demud's lifts after the assembly move a
        time-weighted median by a semitone (Am/1015, steered to its window's edge, ended one under it)."""
        if not self.homes.homes:
            return 0.0
        narrowed = PartHomes(homes=tuple(replace(h, half_width=max(h.half_width - _MARGIN, 0)) for h in self.homes.homes))
        out = home_outliers(notes=placed, homes=narrowed, end=self.end, exempt=self.exempt)
        return sum(max(lo - median, median - hi) for _part, median, (lo, hi) in out)


def steer_for(*, plan: FormalPlan, bar: Fraction, walk: "EpisodeCheck | None" = None) -> HomeSteer:
    """The plan's steer: its drawn homes (none drawn, nothing to hold) and its walking episodes' openings."""
    exempt = tuple(episode_window(ep, bar) for ep in plan.episodes) if plan.episode_idiom else ()
    return HomeSteer(homes=plan.part_homes, end=plan.body_bars * bar, exempt=exempt, walk=walk)
