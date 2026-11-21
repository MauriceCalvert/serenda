"""The woven IDIOMS a brief names (split from `ResolvedBrief` under M008: that record stood at its cap). Each is the name of
mined data a woven piece follows, or a fact the suite hands it, read flat from the genre or suite YAML and written flat
to the `.brief` (`brief.brief_dump`), so a brief file is unchanged by the grouping.

- ``episode_idiom`` -- the Bach POPULATION block of data/mined/nvoice/episode_idiom/episode_idiom.yaml whose idiom the
  FRAGEN episodes follow (design_fortspinnung.md S8.5.2); routed to `FormalPlan.episode_idiom`, where it switches the
  walking-bass episodes on (`weave.weave_walk_fill`). "": the march.
- ``restatement_variation`` -- the slice of mined restatement counts each woven middle statement is VARIED by at plan
  time (`planner.entry_variation`; docs/Tier3_Design/toccata/toccata_implement.md S4a, V). "": every statement plain.
- ``opening_cell`` -- the signed diatonic intervals of the work's OPENING cell (`assembly.opening_cell`, handed on by
  the suite: toccata_implement.md S4c item 8), which the subject draw ranks its rows' heads against
  (`subject_head_rank`). (): the draw as before.
- ``development_keys`` -- how many keys the imitative route's development visits (toccata_implement.md S4e: the
  capriccio's slow imitative section takes one, as a long subject's route does). 0: the genre's own draw.
- ``avoid_subjects`` -- the library stems the suite's earlier movements PLAYED (`ComposeResult.drawn_subject`, handed
  on with the opening cell): the subject draw leaves them out, so each woven movement states its own subject (S4e).
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class WovenIdioms:
    episode_idiom:         str = ""
    restatement_variation: str = ""
    opening_cell:          tuple[int, ...] = ()
    development_keys:      int = 0
    avoid_subjects:        tuple[str, ...] = ()
    closing_episode_bars:  int = 0
