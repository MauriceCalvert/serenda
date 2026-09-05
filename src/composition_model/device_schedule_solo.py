"""The `D.solo` block's CARRIER: which register plays the unaccompanied line (finding #0359).

Split out of device_schedule_model, which sits exactly on the M008 cap (the same reason
device_schedule_geometry was split out of it). ``solo_bars`` -- WHICH bars are solo -- stays in
geometry beside the tiling it re-walks; this module owns only WHICH VOICE survives them, the
question geometry never asked.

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
from common.domain import FigurationSpec, ResolvedBrief, Scoring
from common.voice_layout import VoiceLayout, from_scoring
from register.span_frame import span_roles

# The solo carrier's own stream, distinct from the cell / develop / relief / peer draws so the
# register choice varies per seed without perturbing any of them (A005).
_SOLO_LEAD_RNG_SALT: int = 0x5010


def solo_lead_role(*, brief: ResolvedBrief) -> str:
    """Which register carries this PIECE's unaccompanied passages -- one draw for the whole
    piece, so every `D.solo` block commits together the way a Bach movement does. Pure in the
    brief's seed, so every seam that asks gets the same answer without carrying it (A005)."""
    drawn: float = random.Random(brief.seed + _SOLO_LEAD_RNG_SALT).random()
    return "bass" if drawn < SOLO_LOWER_VOICE_PIECE_SHARE else "soprano"


def solo_figure_voice(*, spec: FigurationSpec, scoring: Scoring) -> int:
    """The voice INDEX that survives *spec*'s solo bars: the one carrying the FIGURE.

    Read through ``span_roles`` rather than assumed, so it tracks the span's drawn ``lead_role``
    instead of restating it. A bass-led span puts the figure on the layout's bass seat and this
    returns that index; the retired literal ``0`` returned the register TOP, which is the WALK
    there -- keeping it would strand the accompaniment alone (#0359, the #0344 collapse in a new
    place)."""
    layout: VoiceLayout = from_scoring(scoring=scoring)
    return span_roles(spec=spec, layout=layout).fig_voice
