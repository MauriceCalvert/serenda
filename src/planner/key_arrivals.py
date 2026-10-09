"""Episodes that MODULATE (docs/Tier3_Design/toccata/toccata_implement.md S4c item 4; keys S3 rule 12: 45 of Bach's 106
key changes in the nine toccata fugues come out of an episode, no entry in the three bars before; mined by
`toccata_keys.episode_changes` into the toccata fugue ideas file's `key_changes`). Ours all came with an entry: every
planned area opens on one (`development_tiler`), so every episode was planned in one key.

Where the genre names a restatement slice (the capriccio's fugue alone; "" keeps the journey), each interior arrival but
the return (the last, which the plan approaches by its own cadence and preparation) whose entry is preceded by an
episode of three bars or more MOVES ONE BAR BACK into that episode, at the mined odds: the harmony reaches the new key
a bar before its entry. The episode planner splits a gap at an arrival inside it only where both sides keep
`MIN_EPISODE_BARS` (`episode_planner.split_gaps_at_journeys`), and the walk's landing needs a run bar before it
(`weave_ep_land.direction`): a one-bar side is a structural wall (S4c remedy (b), abandoned after one attempt). So the
moved arrival's episode stays ONE episode across the key change, walked in its first key's frame over a grid whose
last bar is in the new key (the slots' raises sound the new key's leading tone), and the plan's harmony, the episodes' progressions and the seams read this
HARMONIC journey. The plan's own key journey (its areas, each opened by its arrival entry, and what the invariants
check) is unchanged.

Seeded on the piece (A005, `SEED_KEY_ARRIVAL_SALT`); each move is traced.
"""
import random

from common.constants_form import SEED_KEY_ARRIVAL_SALT
from common.domain import CadenceSpec, EntrySpec
from paired_ideas.paired_idea import chance
from paired_ideas.paired_rules import PairedRules, load_rules
from planner.entry_variation import SLICES
from tracer import Tracer

_MIN_EPISODE_BARS: int = 3      # the episode keeps two bars of its own key, then gives one to the new


def harmonic_journey(*, key_journey: list[tuple[int, str]], entries: list[EntrySpec], cadences: list[CadenceSpec],
                     slice_name: str, seed: int, tracer: Tracer) -> list[tuple[int, str]]:
    """*key_journey* with the drawn arrivals moved a bar back into their episodes (module docstring)."""
    if not slice_name:
        return key_journey
    assert slice_name in SLICES, f"restatement_variation {slice_name!r} names no mined slice; one of {sorted(SLICES)}"
    rules: PairedRules = load_rules(SLICES[slice_name])
    rng: random.Random = random.Random(seed + SEED_KEY_ARRIVAL_SALT)
    taken: set[int] = ({b for e in entries for b in range(e.bar, e.bar + e.entry_bars)}
                       | {b for c in cadences for b in range(c.bar - c.bars + 1, c.bar + 1)})
    out: list[tuple[int, str]] = list(key_journey)
    for i in range(1, len(key_journey) - 1):
        bar, key = key_journey[i]
        free: bool = all(b not in taken for b in range(bar - _MIN_EPISODE_BARS, bar))
        if free and bar - _MIN_EPISODE_BARS > key_journey[i - 1][0] and chance(rules.key_changes_from_episode, rng):
            out[i] = (bar - 1, key)
            tracer.trace_decision(f"L2 Modulating episode: the harmony reaches {key} at bar {bar - 1}, a bar before "
                                  f"its entry at bar {bar}")
    return out
