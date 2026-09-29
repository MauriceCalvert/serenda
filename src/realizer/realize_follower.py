"""The carrier-swap follower companion -- the socket's crux (line_engine_socket.md S4).

The one line that is SCHEDULED (lead/follower flips per chord), THREADED (carrier memory that
resets at a swap), and SOFT-COST (an echo-pull + smoothness argmin). Folded into the companion
socket with three reconciliations:

- **Hard authority stays single (S4.1).** The `100*[parallel]` term is DELETED from the ranking and
  lifted into the `realize_parallel_filter.clean_own_side` filter (widen-or-throw). The remaining
  `echo(3)+smooth(1)` cost ranks ONLY among already-clean candidates, so the follower is a selection
  among legal notes; `find_pair_parallels` is the one hard authority.
- **Threaded memory is an immutable `CarrierToken` (S4.3),** read from the ctx, advanced by the driver.
  (The carrier-swap dialogue driver that scheduled and reset it, `realize_dialogue`, was test-only and
  was deleted at the parts core's K3, address-or-delete; the follower stays bound as the `follower`
  companion name in `realize_companion_table`.)
- **The follower is companion-EXEMPT (S4).** It is never fed to `assert_run_realizes`; a held 5/16
  follower has a denominator-16 duration the frame-hold contract (`FRAME_DENOM_MAX=4`) rejects. The
  socket figure-checks only the runner window, exactly as `drone_bar` is exempt today.
"""
from __future__ import annotations

from fractions import Fraction

from realizer.realize_companion_ctx import CompanionCtx
from realizer.realize_context import RawNote
from realizer.realize_degree import degree_in_key
from realizer.realize_parallel_filter import clean_own_side

_W_ECHO: int = 3            # move WITH the lead (answer._W_ECHO, the 100-term now filtered out)
_W_SMOOTH: int = 1          # stay near the last follower pitch (answer._W_SMOOTH)
_FOLLOWER_INTENSITIES: frozenset[str] = frozenset({"held", "sparse"})


def _sign(x: int) -> int:
    return (x > 0) - (x < 0)


def _pick_rung(*, clean: list[int], prev_foll: int | None, prev_lead: int | None, anchor: int, lead_now: int) -> int:
    """The chosen follower rung among the CLEAN candidates. Prev-less (a swap opener or cold start):
    the nearest-anchor seat (answer._seat_answer; the filter already removed the seam parallels). In
    dialogue: argmin of echo+smooth, ties -> lower rung (answer._choose_rung)."""
    if prev_foll is None or prev_lead is None:
        return min(clean, key=lambda m: (abs(m - anchor), m))
    lead_dir: int = _sign(lead_now - prev_lead)
    return min(
        clean,
        key=lambda m: (_W_ECHO * abs(_sign(m - prev_foll) - lead_dir) + _W_SMOOTH * abs(m - prev_foll), m),
    )


def _durations(*, intensity: str, span: Fraction) -> list[Fraction]:
    """The follower's attack rhythm over the window (answer._follower_durations). `held` sustains one
    note; `sparse` re-strikes with a 16th-grid split (oblique against the moving lead)."""
    if intensity == "held":
        return [span]
    grid: Fraction = Fraction(1, 16)
    first: Fraction = max(grid, (span // 2 // grid) * grid)
    return [first, span - first] if span - first >= grid else [span]


def _lead_at(*, onset: Fraction, dur: Fraction, lead_window: list[RawNote]) -> list[RawNote]:
    """The lead notes sounding over [onset, onset+dur) -- the sub-window a follower note voice-leads
    against. Falls back to the lead note active at `onset` (so a follower note over a lead rest still
    answers the last-sounded lead), else the window's first lead note."""
    end: Fraction = onset + dur
    overlap: list[RawNote] = [n for n in lead_window if n[0] < end and n[0] + n[1] > onset]
    if overlap:
        return overlap
    active: list[RawNote] = [n for n in lead_window if n[0] <= onset]
    return active[-1:] if active else lead_window[:1]


def echo_follower(ctx: CompanionCtx) -> list[RawNote]:
    """The follower's notes for ONE chord window. Each note is INDEPENDENTLY voice-led (answer.py
    recomputes the rung per note): a held window is one note; a sparse window is a 2-note dyad whose
    second note answers the lead afresh with the first as its new `prev`. Reads the lead from `placed`
    (partner_notes); no mutation (V001). The next CarrierToken is the driver's to thread."""
    assert ctx.intensity in _FOLLOWER_INTENSITIES, (
        f"echo_follower got intensity {ctx.intensity!r}; the follower is {sorted(_FOLLOWER_INTENSITIES)} "
        f"(drone/tacet route to their own companions, never here)"
    )
    lead_window: list[RawNote] = ctx.partner_notes()
    assert lead_window, (
        f"echo_follower has no committed lead in window [{ctx.win_start}, {ctx.win_end}) -- the runner "
        f"must be placed before the follower (the driver commits `placed[lead]` first)"
    )
    # #0122 seam bridge: at a swap the dialogue prev is null, so the FIRST note vetoes/anchors against
    # the SURVIVING physical vertical (seam_*) -- the melodic thread reset, the D013 constraint did not.
    prev_foll: int | None = ctx.carry.prev_foll
    prev_lead: int | None = ctx.carry.prev_lead
    onset: Fraction = ctx.win_start
    out: list[RawNote] = []
    for dur in _durations(intensity=ctx.intensity, span=ctx.win_end - ctx.win_start):
        sub: list[RawNote] = _lead_at(onset=onset, dur=dur, lead_window=lead_window)
        lead_now: int = sub[0][2]
        # Anchor (where the ladder centres) priority: the dialogue memory, then the companion's
        # OWN-register seed (a swap opener on a voice whose register differs from the lead's -- the seam
        # is the OTHER voice's register and must NOT pull this one there), then the seam, then the lead.
        # The seam still drives the #0122 VETO below (prior_foll), just not the register anchor.
        anchor: int = prev_foll if prev_foll is not None else (
            ctx.seat_hint if ctx.seat_hint is not None else (
                ctx.carry.seam_foll if ctx.carry.seam_foll is not None else lead_now))
        prior_lead: int | None = prev_lead if prev_lead is not None else ctx.carry.seam_lead
        prior_foll: int | None = prev_foll if prev_foll is not None else ctx.carry.seam_foll
        clean: list[int] = clean_own_side(
            chord_pcs=ctx.slot.chord_pcs, anchor=anchor, is_upper=ctx.roles.is_upper,
            win_start=onset, win_end=onset + dur, lead_window=sub,
            prior_lead=prior_lead, prior_foll=prior_foll, band=ctx.band,
        )
        rung: int = _pick_rung(clean=clean, prev_foll=prev_foll, prev_lead=prev_lead, anchor=anchor, lead_now=lead_now)
        out.append((onset, dur, rung, degree_in_key(pitch=rung, local_key=ctx.slot.local_key)))
        prev_foll, prev_lead = rung, lead_now
        onset += dur
    return out
