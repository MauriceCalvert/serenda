"""The SHIPPED canon lock -- the v1 derivation, kept whole until its deletion gate.

`comes(t) == dux(t - distance_bars) + interval_semitones`, EVERYWHERE (finding #0136). It is the
other of the two models `domain_canon` carries through the staged migration
(`docs/Tier3_Design/canon_engine.md` section 11), and the one that goes away: the general engine
(`CanonSpec` and its parts) replaces it once it has been auditioned against it, and at that gate
this file is deleted rather than untangled from the model that survives.

Separated for exactly that reason -- and because `domain_canon` had grown past the M008 cap as the
general model gained the breathing fields, so the cut had to fall somewhere. It falls between the
two models rather than through either, which is the seam the migration already draws.

Re-exported by `common.domain_canon`, so every existing importer reads `CanonLock` from where it
always did and the split is invisible outside these two files.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class CanonLock:
    """The shipped dux/comes lock: comes(t) == dux(t - distance_bars) +
    interval_semitones, EVERYWHERE. Frozen (hashable) so it rides the frozen
    ResolvedBrief."""

    distance_bars: int
    interval_semitones: int
