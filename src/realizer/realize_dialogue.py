"""The carrier-swap dialogue span driver (line_engine_socket.md S4.2).

The socket's first real user: it assigns `runner_voice`/`holder_voice` per WINDOW from the schedule
bool (`lead_high`), runs the RUNNER (the figure line) then the FOLLOWER companion against it, and
threads the immutable `CarrierToken` by return -- calling `.swap()` when the schedule flips (the crux
S4.3 differential reset). The runner is figure-checked by its own contract; the follower is exempt (S4).
The engine only obeys its `LineRoles`; role assignment lives here, off the schedule, not on the engine.

The runner is injected (`lead_of`) so the driver is testable in isolation without the full recipe
machinery -- the spike (S9) and the socket tests supply a simple runner. `placed` snapshots the runner
so the follower vetoes against exactly the lead already committed this window.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Callable

from checker.piece_checker_parallels import find_pair_parallels
from common.domain import HarmonicGrid, Note, Scoring
from common.range_guard import assert_in_range
from figuration._emit import RawVoices, spell_and_emit

from realizer.realize_carrier import CarrierToken, advance_carrier, fresh_token
from realizer.realize_companion_ctx import CompanionCtx
from realizer.realize_companion_table import companion_of
from realizer.realize_context import RawNote
from realizer.realize_roles import LineRoles
from realizer.realize_window import ChordWindow

_LOG = logging.getLogger(__name__)

# The runner is a function of a window + its resolved role -> the lead line for that window.
LeadOf = Callable[[ChordWindow, LineRoles], list[RawNote]]


@dataclass(frozen=True)
class DialogueWindow:
    """One scheduled chord window (S4.2): the harmonic window, whether the HIGH voice leads it, and
    the follower's rhythmic intensity. A run of these is the dialogue stretch."""
    window:    ChordWindow
    lead_high: bool
    intensity: str


def _roles(*, voice: int, high_voice: int, partner: int) -> LineRoles:
    """The role of one line: upper iff it writes the high voice; vetoes against its partner. Tradeable
    (either register may lead) and yielding (neither line is a fixed ground here)."""
    return LineRoles(
        voice=voice, is_upper=(voice == high_voice), partner_voices=(partner,),
        tradeable=True, yields_on_parallel=True,
    )


def run_dialogue(
    *, windows: list[DialogueWindow], lead_of: LeadOf, high_voice: int = 0, low_voice: int = 1,
    carry: "CarrierToken | None" = None, seat_of: "Callable[[int], int] | None" = None,
    band_of: "Callable[[int], tuple[int, int]] | None" = None,
) -> tuple[RawVoices, CarrierToken]:
    """Run the dialogue: per window seat the runner in the lead voice, answer with the follower, thread
    the token (swapping on a schedule flip). `seat_of(voice) -> midi` supplies each voice's own-register
    cold-start seed (a keyboard's fixed hand ranges). Returns the accumulated RawVoices + the token."""
    raw: RawVoices = {high_voice: [], low_voice: []}
    token: CarrierToken = carry if carry is not None else fresh_token()
    prev_high: bool | None = None
    for dw in windows:
        lead_voice: int = high_voice if dw.lead_high else low_voice
        foll_voice: int = low_voice if dw.lead_high else high_voice
        if prev_high is not None and dw.lead_high != prev_high:
            token = token.swap()                       # the carrier flip: differential reset (S4.3)
        prev_high = dw.lead_high
        lead_notes: list[RawNote] = lead_of(dw.window, _roles(voice=lead_voice, high_voice=high_voice, partner=foll_voice))
        assert lead_notes, f"runner produced no lead over window [{dw.window.win_start}, {dw.window.win_end})"
        raw[lead_voice].extend(lead_notes)
        ctx = CompanionCtx(
            slot=dw.window.slot, win_start=dw.window.win_start, win_end=dw.window.win_end,
            roles=_roles(voice=foll_voice, high_voice=high_voice, partner=lead_voice),
            placed={lead_voice: tuple(lead_notes)}, carry=token, intensity=dw.intensity,
            seat_hint=(seat_of(foll_voice) if seat_of is not None else None),
            band=(band_of(foll_voice) if band_of is not None else None),
        )
        foll_notes: list[RawNote] = companion_of("follower")(ctx)
        raw[foll_voice].extend(foll_notes)
        token = advance_carrier(carry=token, lead_last=lead_notes[-1][2], foll_last=foll_notes[-1][2])
    return raw, token


def dialogue_notes(
    *, windows: list[DialogueWindow], lead_of: LeadOf, scoring: Scoring, harmonic_grid: HarmonicGrid,
    high_voice: int = 0, low_voice: int = 1, carry: "CarrierToken | None" = None,
) -> tuple[list[Note], CarrierToken]:
    """The socket's render path (parity with render_surface): run the dialogue, then spell BOTH voices
    ONCE through the shared tail (spell_and_emit -> assert_in_range) and log any residual parallel via
    the L017 authority (the follower filters at source, so this is the backstop, D010). Returns the
    span's spelled Notes + the final token -- a render_body-compatible line a composition_model can call."""
    def seat_of(voice: int) -> int:
        """A voice's own-register cold-start seed: the centre of its instrument compass -- so a keyboard
        follower answering across the hands seats in ITS hand, not just above/below the lead."""
        inst = scoring.assignments[voice]
        return (inst.sounding_low + inst.sounding_high) // 2

    def band_of(voice: int) -> tuple[int, int]:
        """A voice's register WINDOW: its instrument's sounding compass (the follower stays inside it)."""
        inst = scoring.assignments[voice]
        return (inst.sounding_low, inst.sounding_high)
    raw, token = run_dialogue(
        windows=windows, lead_of=lead_of, high_voice=high_voice, low_voice=low_voice, carry=carry,
        seat_of=seat_of, band_of=band_of,
    )
    notes: list[Note] = spell_and_emit(raw={v: list(ns) for v, ns in raw.items()}, harmonic_grid=harmonic_grid)
    assert_in_range(notes=notes, scoring=scoring, where="carrier-swap dialogue span")
    high = [n for n in notes if n.voice == high_voice]
    low = [n for n in notes if n.voice == low_voice]
    for fault in find_pair_parallels(high, low, high_voice, low_voice):
        _LOG.warning("dialogue within-span parallel at onset %s: %s", fault.onset, fault.detail)
    return notes, token
