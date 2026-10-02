"""Would the parallel SHADOW's breath landing re-strike in this window? -- the exact question, asked without
refusing (stage A3b's cure of C_17 b16, `output/nvoice_parts/a3b/design.md` rev 3.5).

The shadow's first window joins the line its part continues by its seam shift, which reads the part's last note
before the window (`spun_parallel.shadow_start`, `SpunWindow.prev_second`). A co-run turn that ends that part's line
therefore decides the octave the shadow opens in, and with it whether the shadow's breath landing at its own seat is
the pitch it has just struck -- which `spun_seat_member.seat_member` refuses (L025, L030). `landing_strikes_again`
walks the shadow's own window step to its first landing role and asks the member selection the same question
(`seat_members` empty), so the co-run plan can veto, among its candidates, the close that would make it so
(`planner.spun_corun_fill`). A window with no landing role answers False.

`first_strikes` answers the other question the co-run's close asks of the shadow (A3b.2, revision 4.1 N3): the pitches
the shadow may strike first -- its own step's pick, or, where its first onset is a breath role, every member the
role admits -- so the close is judged for a D013 across the exit barline before it is chosen.
"""
from __future__ import annotations

from common.constants_breath import BREATH_ROLE_LAND
from realizer.spun_parallel import shadow_advance, shadow_onset, shadow_onsets, shadow_ordered, shadow_start
from realizer.spun_parallel_breath import shadow_breath_onset, shadow_roles
from realizer.spun_request import SpunWindow
from realizer.spun_seat_member import seat_members


def first_strikes(window: SpunWindow) -> tuple[int, ...]:
    """The MIDI pitches the shadow, opening *window*, may strike first (module docstring)."""
    table = shadow_roles(window=window, base=shadow_onsets(window))
    state = shadow_start(window, None)
    role = table.roles.get(table.onsets[0])
    if role is None:
        here = shadow_onset(window, 0, table.onsets)
        return (window.seat.pos_midi(shadow_ordered(here, state)[0]),)
    here = shadow_breath_onset(window=window, j=0, onsets=table.onsets, role=role)
    return tuple(window.seat.pos_midi(p) for p in seat_members(onset=here, role=role, prev_pos=state.prev_pos))


def landing_strikes_again(window: SpunWindow) -> bool:
    """Whether the shadow, opening *window* (a span's first: no threaded position), lands at its own seat on the pitch
    it just struck (module docstring)."""
    table = shadow_roles(window=window, base=shadow_onsets(window))
    state = shadow_start(window, None)
    for j, at in enumerate(table.onsets):
        role = table.roles.get(at)
        if role is not None and role.kind == BREATH_ROLE_LAND:
            here = shadow_breath_onset(window=window, j=j, onsets=table.onsets, role=role)
            return not seat_members(onset=here, role=role, prev_pos=state.prev_pos)
        if role is not None:
            return False
        here = shadow_onset(window, j, table.onsets)
        state = shadow_advance(state, here, shadow_ordered(here, state)[0])
    return False
