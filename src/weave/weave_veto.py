"""The woven path's FUSION and COLLISION veto (stage M4, `output/nvoice_parts/m4/design.md` revision 2;
nvoice_parts.md S5.3's woven row): the weave search's gate refuses a block, and the final gate a surface, on which a
vetoed pair of players fuses (a run of fused bars past the formation's `fusion_max_bars`) or collides (two attacks
running in unison, or a unison held past `collision_max_beats`). The predicate is the checker's own ruler core
(`checker.part_fusion_ruler.fusion_hits`, `checker.part_collision_ruler.collision_report` over
`checker.part_slices.slice_table` with `_pair_relations.yaml`), so the weave and the final gate read one definition
(L017). Hard, never weighted: a vetoed candidate is removed.

The PAIR SELECTOR is the formation's shared-home pairs (`Formation.shared_home_pairs`): two players a formation places
in one home are the planned crossers. Every shipped formation has no home group, so the veto is inert on every shipped
piece; T1d widens the selector (the planned co-run pair) without touching the host or the predicate. Kept beside the
pair gate (`weave.weave_gate`), never inside it: that gate is the canons' too, and they must stay byte-identical.
"""
from __future__ import annotations

from dataclasses import dataclass

from checker.part_collision_ruler import collision_report
from checker.part_fusion_ruler import fusion_hits
from checker.part_slices import slice_table
from common.domain import Note, Scoring
from common.pair_relations_load import load_pair_relations
from theory.metre import bar_length, beat_length


@dataclass(frozen=True)
class WeaveVeto:
    """The vetoed pairs (part indices) and the formation's two bounds."""
    pairs: tuple[tuple[int, int], ...]
    fusion_max_bars: int
    collision_max_beats: int

    def __post_init__(self) -> None:
        assert all(a != b for a, b in self.pairs) and self.fusion_max_bars >= 1 and self.collision_max_beats >= 1, (
            f"weave veto {self}: a pair is two parts, and each bound is at least one (the formation's)")


def weave_veto(scoring: Scoring) -> WeaveVeto | None:
    """The scoring's woven veto (module docstring); None for a scoring with no formation (a test complex)."""
    formation = scoring.formation
    if formation is None:
        return None
    return WeaveVeto(pairs=formation.shared_home_pairs(), fusion_max_bars=formation.fusion_max_bars,
                     collision_max_beats=formation.collision_max_beats)


def veto_faults(*, notes: list[Note], metre: tuple[int, int], veto: WeaveVeto | None) -> tuple:
    """The fusion and collision hits on *veto*'s pairs over *notes* (empty == admissible)."""
    if veto is None or not veto.pairs or not notes:
        return ()
    present = {n.voice for n in notes}
    pairs = [p for p in veto.pairs if set(p) <= present]
    if not pairs:
        return ()
    bar = bar_length(metre=metre)
    lines = tuple(bar * i for i in range(int(max(n.onset for n in notes) // bar) + 2))
    table = slice_table(notes=notes, bar_lines=lines)
    relations = load_pair_relations()
    report = collision_report(table, pairs, relations, (beat_length(metre=metre),) * (len(lines) - 1),
                              veto.collision_max_beats, ())
    return (*fusion_hits(table, pairs, relations, veto.fusion_max_bars), *report.hits)
