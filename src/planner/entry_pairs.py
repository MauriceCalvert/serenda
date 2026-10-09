# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Middle entries in PAIRS, one key at a time (docs/Tier3_Design/toccata/toccata_implement.md S4c item 7; keys S3 rule
10: 911 states two entries in each key). Measured over the nine toccata fugues (`tools/toccata_entry_pairs.py`, the
`entry_pairs` block of the capriccio fugue ideas file): 26 of 120 middle entries are followed AT ONCE by another entry in
the same key.

So, where the genre names a restatement slice (the capriccio's fugue alone; "" plans every entry as before), each middle
STATEMENT the development placed as an arrival or in the ground (`arrival`, `trade`: never a panel's, the pile's or the
peroration, whose spans their devices own) draws, at those odds, a PARTNER: the subject again in the same key, in the
next bar, led by the entry's companion part (`common.imitative_parts.companion`), caused `pair`. It needs the bars after
the entry free (no entry or cadence) for the partner and an episode of `_MIN_EPISODE_BARS` after it, which then
shortens by the partner's bars. The partner is a middle statement, so V varies it like any other: the next bar a
variation of the first (his "the next bar is a variation, not a simple transposition").

Seeded on the piece (A005, `SEED_ENTRY_PAIR_SALT`); each partner is traced.
"""
import random
from dataclasses import replace

from common.constants_form import SEED_ENTRY_PAIR_SALT
from common.domain import CadenceSpec, EntrySpec
from common.domain_formation import Formation
from common.imitative_parts import companion
from paired_ideas.paired_idea import chance
from paired_ideas.paired_rules import PairedRules, load_rules
from planner.entry_variation import SLICES
from tracer import Tracer

PAIR_CAUSE: str = "pair"
_PAIRED_CAUSES: frozenset[str] = frozenset({"arrival", "trade"})
_STATEMENT: str = "statement"
_MIN_EPISODE_BARS: int = 2      # the episode after a pair keeps a lapped bar and its landing


def _room(entry: EntrySpec, taken: set[int], total_bars: int) -> int:
    """The free bars after *entry*, up to the next entry, cadence or the end."""
    at: int = entry.bar + entry.entry_bars
    return next((b for b in range(at, total_bars + 1) if b in taken), total_bars + 1) - at


def _partner(entry: EntrySpec, formation: Formation) -> EntrySpec:
    """The entry's partner (module docstring): the next bar, the companion part leading, its seats swapped."""
    lead: int = companion(formation, entry.lead_voice)
    octaves = {p: entry.octaves[p] for p in (lead, entry.lead_voice) if p in entry.octaves} or entry.octaves
    return replace(entry, bar=entry.bar + entry.entry_bars, lead_voice=lead, cause=PAIR_CAUSE, octaves=octaves,
                   combination=None, sounding_parts=None, varied=None)


def pair_entries(*, entries: list[EntrySpec], cadences: list[CadenceSpec], total_bars: int, formation: Formation,
                 slice_name: str, seed: int, tracer: Tracer) -> list[EntrySpec]:
    """*entries* with each drawn partner after its entry (module docstring); unchanged when *slice_name* is ""."""
    if not slice_name:
        return entries
    assert slice_name in SLICES, f"restatement_variation {slice_name!r} names no mined slice; one of {sorted(SLICES)}"
    rules: PairedRules = load_rules(SLICES[slice_name])
    rng: random.Random = random.Random(seed + SEED_ENTRY_PAIR_SALT)
    taken: set[int] = ({b for e in entries for b in range(e.bar, e.bar + e.entry_bars)}
                       | {b for c in cadences for b in range(c.bar - c.bars + 1, c.bar + 1)})
    out: list[EntrySpec] = []
    for entry in entries:
        out.append(entry)
        eligible: bool = (entry.cause in _PAIRED_CAUSES and entry.treatment == _STATEMENT
                          and _room(entry, taken, total_bars) >= entry.entry_bars + _MIN_EPISODE_BARS)
        if not eligible or not chance(rules.entry_pairs, rng):
            continue
        out.append(_partner(entry, formation))
        taken |= set(range(out[-1].bar, out[-1].bar + entry.entry_bars))
        tracer.trace_decision(f"L2 Pair bar {out[-1].bar} {entry.local_key}: the subject again in part "
                              f"{out[-1].lead_voice}, after the bar-{entry.bar} {entry.cause} in part {entry.lead_voice}")
    return out
