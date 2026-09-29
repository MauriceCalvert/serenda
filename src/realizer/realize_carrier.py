"""The companion's threaded memory -- an immutable token (line_engine_socket.md S4.3).

The fortspinnung dialogue threaded a MUTABLE `PeriodThreads` scratch (period_threads.py: a bundle
of DialogueThread/LeadThread/LowThread/...). The socket replaced it with a frozen `CarrierToken`
threaded exactly as `pack_runs` threads `run_ordinal`/`notes_before`: passed in on the ctx,
returned by the driver, never mutated in place (V001). (The cross-span seam's `SeamCarry` is frozen
too, but the span-render loop builds it from what each span rendered -- `seam_carry.span_close` --
rather than taking it back from the driver.)

The one driver is `realize_span`: it seeds the token's `low_seat` with the planned pedal pitch and
advances it bar to bar by `dataclasses.replace`, so a walking holder walks. The companions read the
rest -- the follower's dialogue answer (`prev_foll`/`prev_lead`) and the `#0122` seam bridge
(`seam_lead`/`seam_foll`, the surviving physical vertical a prev-less opener vetoes against). The
carrier-swap dialogue driver that also advanced and reset them (`realize_dialogue`,
`advance_carrier`, `CarrierToken.swap`/`.boundary`) and the figure seat it alone wrote (`lead_seat`)
were deleted at the parts core's K3, address-or-delete: no compose reached them.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CarrierToken:
    """Immutable companion memory threaded by return (S4.3). Maps onto the mutable
    `PeriodThreads` fields it replaced (DialogueThread.prev_foll/prev_lead, LowThread.prev_low,
    and the executor-local seam pitches promoted to always-on fields)."""
    prev_foll: int | None       # DialogueThread.prev_foll: the follower's last realised pitch
    prev_lead: int | None       # DialogueThread.prev_lead: the lead's last realised pitch
    low_seat:  int | None       # LowThread.prev_low: the descending bass
    seam_lead: int | None       # the surviving physical vertical's upper pitch (#0122, always on)
    seam_foll: int | None       # the surviving physical vertical's lower pitch (#0122, always on)


def fresh_token() -> CarrierToken:
    """The token before any window -- no memory (mirrors `empty_carry`, seam_carry.py)."""
    return CarrierToken(
        prev_foll=None, prev_lead=None, low_seat=None, seam_lead=None, seam_foll=None,
    )
