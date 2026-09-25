"""The carrier-swap follower's threaded memory -- an immutable token (line_engine_socket.md S4.3).

The fortspinnung dialogue threads a MUTABLE `PeriodThreads` scratch (period_threads.py: a bundle
of DialogueThread/LeadThread/LowThread/...). The socket replaces it with a frozen `CarrierToken`
threaded exactly as `pack_runs` threads `run_ordinal`/`notes_before`: passed in on the ctx,
returned by the driver, never mutated in place (V001). (The cross-span seam's `SeamCarry` is frozen
too, but the span-render loop builds it from what each span rendered -- `seam_carry.span_close` --
rather than taking it back from the driver.)

The differential reset is the crux (S4.3). A carrier SWAP clears the dialogue answer (`prev_foll`/
`prev_lead`, was `DialogueThread.restart()`) and the figure seat (`lead_seat`, was `LeadThread.reset()`)
while the descending bass (`low_seat`, `LowThread` -- no reset) and the physical seam survive. The
static<->dialogue texture BOUNDARY is a distinct constructor that resets the dialogue only (was
`DialogueThread.reset()`). The `#0122` seam bridge is native: `seam_lead`/`seam_foll` are always-on
token fields, never cleared at a swap, so a stretch-opening seat (chosen prev-less by nearest-anchor)
vetoes against the surviving physical vertical even though the melodic thread reset.
"""
from __future__ import annotations

from dataclasses import dataclass, replace


@dataclass(frozen=True)
class CarrierToken:
    """Immutable dialogue memory threaded by return (S4.3). Maps 1:1 onto the mutable
    `PeriodThreads` fields it replaces (DialogueThread.prev_foll/prev_lead, LeadThread.prev_seat,
    LowThread.prev_low, and the executor-local seam pitches promoted to always-on fields)."""
    prev_foll: int | None       # DialogueThread.prev_foll: the follower's last realised pitch
    prev_lead: int | None       # DialogueThread.prev_lead: the lead's last realised pitch
    lead_seat: int | None       # LeadThread.prev_seat: the figure's seat (reset on a swap)
    low_seat:  int | None       # LowThread.prev_low: the descending bass -- SURVIVES a swap
    seam_lead: int | None       # the surviving physical vertical's upper pitch (#0122, always on)
    seam_foll: int | None       # the surviving physical vertical's lower pitch (#0122, always on)

    def swap(self) -> "CarrierToken":
        """A carrier swap: null the dialogue answer AND the figure seat; keep the low seat and
        the physical seam (S4.3 -- the union of DialogueThread.restart() + LeadThread.reset())."""
        return replace(self, prev_foll=None, prev_lead=None, lead_seat=None)

    def boundary(self) -> "CarrierToken":
        """A static<->dialogue texture boundary: reset the dialogue ANSWER only, keep everything
        else (S4.3 -- DialogueThread.reset() restricted to the answer pair; the seam persists)."""
        return replace(self, prev_foll=None, prev_lead=None)


def fresh_token() -> CarrierToken:
    """The token before any dialogue window -- no memory (mirrors `empty_carry`, seam_carry.py)."""
    return CarrierToken(
        prev_foll=None, prev_lead=None, lead_seat=None, low_seat=None,
        seam_lead=None, seam_foll=None,
    )


def advance_carrier(*, carry: CarrierToken, lead_last: int, foll_last: int) -> CarrierToken:
    """The token AFTER a dialogue window emits (S4.2/S6): record the answer pair, the figure seat, the
    surviving descending bass and the physical seam. The DRIVER calls `.swap()`/`.boundary()` on the
    result at a role flip / texture boundary; the seam fields it keeps then veto the prev-less opener
    against this window's surviving vertical (#0122). Pure -- threaded by return, never mutated."""
    high: int = max(lead_last, foll_last)
    low: int = min(lead_last, foll_last)
    return replace(
        carry, prev_foll=foll_last, prev_lead=lead_last, lead_seat=lead_last,
        low_seat=low, seam_lead=high, seam_foll=low,
    )
