"""The refusal type the boredom dashboard is built on (T0b).

Its own module so `piece_boredom` and `piece_harmony_stasis` can both name it without a
cycle: the profile imports the harmonic measures, and those measures must be able to
refuse.

`vm_implementation.md` S3.1, restating what `analysis/proof/roundtrip.py` says in its own
scope note: **a gate that cannot check must REFUSE, never pass.** This type is what makes
that structural rather than a convention -- a measure returns `float | Unchecked`, so a
caller cannot read a refusal as a number without noticing, and there is no sentinel value
(0.0, -1, None) that could be averaged into a band or counted as in-band by accident.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Unchecked:
    """A measure outside its own competence. NOT a score, and never a pass.

    `measure` names what refused, `reason` says why in terms a reader can act on -- the
    distinction between "this grammar holds" and "this grammar was not checked".
    """
    measure: str
    reason: str
