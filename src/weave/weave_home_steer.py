# Duration convention: whole-note units (Fraction(1,4) = crotchet).
"""His R16 held BY CONSTRUCTION (docs/Tier3_Design/plan_execute.md S4.2, S7.3): the weave's executor keeps every drawn
part's running body median inside its home window (`weave_home_median`, the rule the finished body is read by). Where
the first candidate that passes a station's gate leaves a part's running median outside its window, the executor
prices the next few passing candidates and takes the one that leaves the least drift (`weaver_search._try`); a
station whose first passing candidate drifts nothing is untouched.

**The steer reads what is finally SOUNDED** (S7.3.3). Two stages move notes after the executor: the demud lifts
sub-bass notes an octave (`weave_demud_reach`), and the rest pass shortens tails, removing at most a known share of a
part's time (`weave_rest_pass.breath_share`). A time-weighted median of a diatonic line moves by SCALE STEPS, so no
margin in semitones can hold it: trio_sonata Cm/1021's inner part, steered to 72 (a one-semitone margin inside 71-81),
fell to 70 when the rest pass clipped a few of its higher notes, since C minor has no 71. So the steer reads each
window's edge under the worst those stages can do. The floor is read on the notes as they stand (a lift only raises),
at the quantile 1/2 - s/2, where s is the part's breath share: if the rest pass takes all of s from above, the median
still sits at or above it. The ceiling is read with every liftable note lifted, at 1/2 + s/2. The bound is the
stages' own, so nothing here is tuned.
"""
from dataclasses import dataclass
from fractions import Fraction
from typing import TYPE_CHECKING

from common.domain import FormalPlan
from common.domain_part_homes import PartHomes
from common.time_weighted import weighted_quantile
from weave.weave_complex import Band, WeaveComplex
from weave.weave_demud_reach import liftable, lifted
from weave.weave_note import Placed
from weave.weave_rest_pass import breath_share
from weave.weave_walk_frame import episode_window

if TYPE_CHECKING:
    from weave.weave_episode_check import EpisodeCheck

_MEDIAN: float = 0.5


@dataclass(frozen=True)
class HomeSteer:
    """The drawn homes the executor holds, the body's end and the spans R16 does not read (a walked plan's episodes),
    each part's breath share and compass (module docstring)."""
    homes: PartHomes
    end: Fraction
    exempt: tuple[tuple[Fraction, Fraction], ...]
    share: dict[int, Fraction]
    compass: dict[int, Band]
    walk: "EpisodeCheck | None" = None        # the walking episodes' openings (`weave_episode_check`)

    def drift(self, placed: list[Placed]) -> float:
        """How far, in semitones summed over the drawn parts, *placed*'s running medians could lie outside their
        windows once the demud and the rest pass have run (module docstring); 0 where no part can leave."""
        out: float = 0.0
        for home in self.homes.homes:
            mine = [p for p in placed if p.voice == home.part and p.onset < self.end
                    and not any(lo <= p.onset < hi for lo, hi in self.exempt)]
            if not mine:
                continue
            spread: float = float(self.share[home.part]) / 2
            floor = weighted_quantile([(p.pitch, float(p.duration)) for p in mine], _MEDIAN - spread)
            ceiling = weighted_quantile([(lifted(p) if liftable(p, self.compass) else p.pitch, float(p.duration))
                                         for p in mine], _MEDIAN + spread)
            lo, hi = home.window
            out += max(lo - floor, 0.0) + max(ceiling - hi, 0.0)
        return out


def steer_for(*, plan: FormalPlan, bar: Fraction, cx: WeaveComplex, walk: "EpisodeCheck | None" = None) -> HomeSteer:
    """The plan's steer: its drawn homes (none drawn, nothing to hold), the weave's breath shares and compass, and its
    walking episodes' openings."""
    exempt = tuple(episode_window(ep, bar) for ep in plan.episodes) if plan.episode_idiom else ()
    return HomeSteer(homes=plan.part_homes, end=plan.body_bars * bar, exempt=exempt, share=breath_share(cx.parts),
                     compass=cx.compass, walk=walk)
