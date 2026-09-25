"""The solo line's walk GRAMMAR: how a chord moves and holds on a FREE bar line (cello_prelude.md S8.11).

Split from `solo_line_walk` (M008). One promoted table, the slice grammar's `walk_free.yaml` `free_grammar`
(`data/grammars/<slice>/`, the slice the genre names with `walk_grammar:` -- `solo_line_slice`; both preludes name
`bowed_prelude`): Bach's downbeat bar lines outside the static pedals and his harmonic devices, by the mode of
the leaving chord's key and the degree it leaves -- where it moved (`moves`) and how often it stayed
(`holds`). It is measured where the walk draws: the walk places no device (the device path left with the weave,
`docs/Tier3_Design/cello_prelude_passage.md` S5.5), and a table that also counted the devices' links would draw
their falling fifths as free moves. Every row is checked at load -- its
moves must add up to the times it changed -- so a mis-promoted table fails here, not as a skewed walk.
"""
from __future__ import annotations

from dataclasses import dataclass

from composition_model.solo_line_slice import read_grammar
from composition_model.solo_line_walk_rules import NUMERALS

_GRAMMAR = "walk_free.yaml"
_MODES = ("major", "minor")


@dataclass(frozen=True)
class WalkGrammar:
    """The free grammar by mode: `moves[mode][a][b]` counts a -> b, `leaves[mode][a]` how often a moved,
    `holds[mode][a]` the share of free bar lines on which a chord of degree a is held."""
    moves:  dict[str, dict[str, dict[str, int]]]
    leaves: dict[str, dict[str, int]]
    holds:  dict[str, dict[str, float]]

    def hold(self, mode: str, degree: str) -> float:
        """A degree never left freely was never held, so it holds with weight 0."""
        return self.holds[mode].get(degree, 0.0)

    def move(self, mode: str, degree: str, to: str) -> float:
        left = self.leaves[mode].get(degree, 0)
        return self.moves[mode].get(degree, {}).get(to, 0) / left if left else 0.0


def load_walk_grammar(*, slice_name: str) -> WalkGrammar:
    """The slice's promoted free grammar, every row checked against its own count."""
    path = f"{slice_name}/{_GRAMMAR}"
    block = read_grammar(slice_name=slice_name, name=_GRAMMAR)["free_grammar"]
    moves = {mode: {d: dict(row) for d, row in block["moves"]["value"][mode].items()} for mode in _MODES}
    counts = {mode: dict(block["holds"]["value"][mode]) for mode in _MODES}
    for mode in _MODES:
        for d, c in counts[mode].items():
            assert d in NUMERALS and sum(moves[mode].get(d, {}).values()) == c["changed"], (
                f"{path}: the free {mode} row {d} moved {sum(moves[mode].get(d, {}).values())} times but the "
                f"holds say it changed {c['changed']}")
        assert set(moves[mode]) <= set(counts[mode]), f"{path}: a {mode} degree moves but has no hold count"
    leaves = {mode: {d: int(c["changed"]) for d, c in counts[mode].items()} for mode in _MODES}
    holds = {mode: {d: c["held"] / (c["held"] + c["changed"]) for d, c in counts[mode].items()} for mode in _MODES}
    return WalkGrammar(moves=moves, leaves=leaves, holds=holds)
