"""The line role model -- capabilities are data (line_engine_socket.md S3).

`LineRoles` carries a note-making line's IDENTITY, not a register name (D011: a line is
its ROLE, never "bass"/"soprano"). Its capabilities are declared DATA, not runtime asserts:
`tradeable` turns the held-bass families' current `assert lead_role == 'soprano'` trap into a
planner-readable fact, and `yields_on_parallel=False` models both a sacred ground ostinato and
an external soloist with one flag -- the fixed line is committed first, the companion yields
around it. Frozen (L022); a pure fact bundle the driver resolves per WINDOW off the schedule.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LineRoles:
    """One line's role and its declared capabilities (S3). `partner_voices` names the voices
    this line vetoes against in `CompanionCtx.placed`; `is_upper` is the L004 vertical sense
    (voice 0 stays above voice 1). `tradeable` records whether this role may be led from the
    low register (replacing the runtime lead-role trap). `yields_on_parallel=False` marks a
    FIXED line (a ground, an external soloist) that is committed first; its partner yields."""
    voice:              int                 # 0-based index this line writes
    is_upper:           bool                # L004: voice 0 stays above voice 1
    partner_voices:     tuple[int, ...]     # voices this line vetoes against in `placed`
    tradeable:          bool                # may this role be led from the low register?
    yields_on_parallel: bool                # False = fixed line; the partner yields instead

    def __post_init__(self) -> None:
        assert self.voice >= 0, f"LineRoles.voice must be a 0-based index, got {self.voice}"
        assert self.voice not in self.partner_voices, (
            f"LineRoles for voice {self.voice} lists itself in partner_voices "
            f"{self.partner_voices!r} -- a line never vetoes against itself"
        )
