"""The line role model (line_engine_socket.md S3).

`LineRoles` carries a note-making line's IDENTITY, not a register name (D011: a line is
its ROLE, never "bass"/"soprano"): which voice it writes, its vertical sense, and whom it
vetoes against. Frozen (L022); a pure fact bundle the render builds per window
(`realize_span._companion_ctx`, one per bar, for the pedal span's holder). (The
declared capabilities `tradeable` and `yields_on_parallel` had no reader and were deleted
at the parts core's K3, address-or-delete.)
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LineRoles:
    """One line's role (S3). `partner_voices` names the voices this line vetoes against in
    `CompanionCtx.placed`; `is_upper` is the L004 vertical sense (voice 0 stays above voice 1)."""
    voice:              int                 # 0-based index this line writes
    is_upper:           bool                # L004: voice 0 stays above voice 1
    partner_voices:     tuple[int, ...]     # voices this line vetoes against in `placed`

    def __post_init__(self) -> None:
        assert self.voice >= 0, f"LineRoles.voice must be a 0-based index, got {self.voice}"
        assert self.voice not in self.partner_voices, (
            f"LineRoles for voice {self.voice} lists itself in partner_voices "
            f"{self.partner_voices!r} -- a line never vetoes against itself"
        )
