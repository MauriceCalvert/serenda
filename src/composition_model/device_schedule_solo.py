"""The `D.solo` block's CARRIER: which part plays the unaccompanied line (finding #0359).

Split out of device_schedule_model (M008), as device_schedule_geometry was. WHICH bars are solo
is the owner schedule's (its `solo` turns, S1.0 C21); this module owns only WHICH PART carries
them: the formation's foundation (the lower voice) or its first part (the upper), one draw per piece. The owner schedule seats that register as the span's runner, and the texture planner seats the
other voice T (S1.0 C7), which the render does not render (S1.4 B1: the runner alone).

**Why a draw at all.** The engine could not state a bass solo in any genre at any seed, because
two independent literals agreed by accident: `device_isa._spin` seated a plain state spin
``role="soprano"``, and render seam 3b kept ``n.voice == 0``. Neither had a corpus behind it, and
because both said "soprano" the pair looked coherent -- keeping voice 0 happened to keep the
FIGURE. Change either alone and the solo keeps the WALK: an unaccompanied accompaniment.

**Why per PIECE.** The corpus states this as a commitment a movement makes, not a coin it flips
per bar: of the mined preludes' two-voice movements carrying a single-line bar, four of twenty-one
give one to the lower voice, and those four give it nearly all of theirs (0/37, 0/9, 1/8) while
the other seventeen never do it once. So ONE draw, on its own salted stream (A005), shared by
every solo block in the piece. The rate and its provenance are
``constants_two_voice_texture.SOLO_LOWER_VOICE_PIECE_SHARE``.
"""
from __future__ import annotations

import random

from common.constants_two_voice_texture import SOLO_LOWER_VOICE_PIECE_SHARE
from common.domain import ResolvedBrief
from common.domain_formation import Formation

# The solo carrier's own stream, distinct from the cell / develop / relief / peer draws so the
# register choice varies per seed without perturbing any of them (A005).
_SOLO_LEAD_RNG_SALT: int = 0x5010


def solo_lead_part(*, brief: ResolvedBrief, formation: Formation) -> int:
    """Which part carries this PIECE's unaccompanied passages -- the formation's foundation (the lower voice)
    at the corpus's lower-voice share, else its first part -- one draw for the whole piece, so every `D.solo`
    block commits together the way a Bach movement does. Pure in the brief's seed, so every seam that asks
    gets the same answer without carrying it (A005)."""
    drawn: float = random.Random(brief.seed + _SOLO_LEAD_RNG_SALT).random()
    return formation.foundation() if drawn < SOLO_LOWER_VOICE_PIECE_SHARE else formation.first_in_order()

