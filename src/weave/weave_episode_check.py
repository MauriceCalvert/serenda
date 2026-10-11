# Duration convention: whole-note units (Fraction(1,4) = crotchet).
"""A walked episode's OPENING read in step with the assembly (docs/Tier3_Design/plan_execute.md S7.3.1): a block whose
notes reach a planned walking episode's start is taken only where the walk can begin after it -- its first walking
half bar offers a figure that joins the foundation's last note before it (`weave_ep_content.contents`, first half
bar). Bm/1013 and Gm/1007 died after the whole assembly: the block before the episode left the bass on G3 (Eb3), a
tritone from every tone of the episode's first chord, with no quaver free for a lead-in. Only the opening is read --
the whole walk's DP is the walk's own, after the rest pass (reading it here put two works past 180 s).
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain import FormalPlan
from weave.weave_complex import WeaveComplex
from weave.weave_ep_content import contents, walking
from weave.weave_note import Placed, to_notes
from weave.weave_walk_fill import replaced_march
from weave.weave_walk_frame import episode_window
from weave.weave_walk_frame_build import frame_for
from weave.weave_walk_step import prev_bass


@dataclass(frozen=True)
class EpisodeCheck:
    """The plan's walking episodes, their openings read against the surface as it is assembled."""
    plan: FormalPlan
    home: WeaveComplex
    spans: tuple[tuple[Fraction, Fraction], ...]

    def opens(self, placed: list[Placed], block: list[Placed]) -> bool:
        """Whether every walking episode whose start *block* reaches can begin after *placed* (the block included,
        the marches an episode replaces left out); True where the block reaches none."""
        bar = Fraction(self.home.metre[0], self.home.metre[1])
        lo: Fraction = min(p.onset for p in block)
        hi: Fraction = max(p.onset + p.duration for p in block)
        for index, ep in enumerate(self.plan.episodes):
            window = episode_window(ep, bar)
            if not lo < window[0] <= hi:
                continue
            notes = to_notes([p for p in placed if not replaced_march(p, window)], self.home.key)
            if not any(_opens(frame_for(plan=self.plan, index=index, home=self.home, notes=notes, spans=self.spans,
                                        varied=varied))
                       for varied in ((True, False) if ep.material is not None else (False,))):
                return False
        return True


def _opens(fr) -> bool:
    """Whether the walk's first half bar offers a figure joining the foundation's note before it."""
    ks = walking(fr)
    return not ks or bool(contents(fr, ks[0], prev_bass(fr), True))


def check_for(*, plan: FormalPlan, home: WeaveComplex, spans: tuple[tuple[Fraction, Fraction], ...]
              ) -> EpisodeCheck | None:
    """The plan's episode check, None where its episodes do not walk."""
    return EpisodeCheck(plan=plan, home=home, spans=spans) if plan.episode_idiom else None
