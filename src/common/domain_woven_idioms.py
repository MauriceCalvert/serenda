"""The woven IDIOMS a brief names (split from `ResolvedBrief` under M008: that record stood at its cap). Each is the name of
mined data a woven piece follows, read flat from the genre or suite YAML and written flat to the `.brief`
(`brief.brief_dump`), so a brief file is unchanged by the grouping.

- ``episode_idiom`` -- the Bach POPULATION block of data/mined/nvoice/episode_idiom/episode_idiom.yaml whose idiom the
  FRAGEN episodes follow (design_fortspinnung.md S8.5.2); routed to `FormalPlan.episode_idiom`, where it switches the
  walking-bass episodes on (`weave.weave_walk_fill`). "": the march.
- ``restatement_variation`` -- the slice of mined restatement counts each woven middle statement is VARIED by at plan
  time (`planner.entry_variation`; docs/Tier3_Design/toccata/toccata_implement.md S4a, V). "": every statement plain.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class WovenIdioms:
    episode_idiom:         str = ""
    restatement_variation: str = ""
