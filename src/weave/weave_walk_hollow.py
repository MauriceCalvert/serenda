"""COST -- Bob's HOLLOW DOWNBEAT (docs/Tier3_Design/toccata/toccata_implement.md S4t): a walk seat on a BAR's first
beat where every upper part sounding with it shares its pitch class -- the bar opens on bare octaves or a unison.

Bob, blind on the woven fugues (D/1010 b48, 54, 59, 64; Gm/1005 b61-62; C/1002 b24): "bare octave downbeats". Measured
on the downbeats where two or more parts sound: J. S. Bach's 45 three- and four-voice WTC fugues, a median 0 % of them
hollow (p90 3.4 %, max 9.4 %); ours 6.2-13.9 %, every one inside a walked EPISODE. A cost, one unit a hollow downbeat,
never a veto (CLAUDE.md, out of the rut: a listener's fault is a cost); no checker kind reads it.
"""
from collections.abc import Sequence

from common.domain import Note

_PITCH_CLASSES: int = 12


def hollow_downbeats(seats: Sequence[Note], uppers: Sequence[Note], *, bar_start: int) -> int:
    """1 where a seat of *seats* falls on *bar_start* (ticks) and every note of *uppers* sounding there -- one at least
    -- shares its pitch class, else 0."""
    for s in seats:
        if s.onset.ticks != bar_start:
            continue
        sounding = [u.pitch for u in uppers if u.onset.ticks <= bar_start < u.onset.ticks + u.duration.ticks]
        return int(bool(sounding) and all((p - s.pitch) % _PITCH_CLASSES == 0 for p in sounding))  # lawcheck: L028 pc
    return 0
