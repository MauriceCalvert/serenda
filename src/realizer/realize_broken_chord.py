"""The `broken_chord` runner primitive -- F.arpeggio (recipe_driven_realizer.md S5.1).

ONE run: N chord tones swept MONOTONICALLY along the ladder (never turning around within the run,
so `osc_mask` stays all-False and the run re-DETECTs as F.arpeggio, not F.osc_axis -- the confirmed
0.58-recall leak, S2.3/P2). N and the note-value grain come from the mined recipe; the mined
`contour` sets the run's sweep DIRECTION (arch/up -> ascending, down -> descending).

Successive runs in a bar CASCADE: each starts a rung higher than the last (an octave-bounded rise,
the S5.1 octave-reset via a bar-global note index), so the bar climbs instead of restating one
figure -- momentum, not a study (operator ear 2026-07-16). The gather's FINAL bar is the `cadence_arch`:
it climbs to the summit then descends chord-tones to the chord base over the last beat, funnelling the
run DOWN into the low cadence register instead of being cut off at its apex (the seam fix, operator/Bob
2026-07-16). Every pitch is an EXPLICIT ladder position (L025); onsets go through the bar budget (R016).
"""
from __future__ import annotations

from fractions import Fraction

from realizer.realize_context import RawNote, RealizeCtx
from realizer.realize_ladder import chord_tone_pos, degree_of_pos
from realizer.realize_resolve import FINEST_DENOM, resolve_contour, resolve_currency, resolve_run_len

# The rising arpeggio spans this many chord-tone rungs (~2 octaves) before octave-resetting (S5.1).
# It is a bar-CONTINUOUS climb indexed by the bar-global note counter, so consecutive notes differ
# by one rung and two-apart notes differ by two (mod the span, never 0) -- osc-clean by construction,
# across run and grain boundaries. >3 (more than one triad) so the bar CLIMBS, not restates a figure.
_ARPEGGIO_SPAN_RUNGS: int = 6


def _note(ctx: RealizeCtx, onset: Fraction, duration: Fraction, rung: int) -> RawNote:
    pos = chord_tone_pos(base_pos=ctx.fig_base_pos, rung=rung, slot=ctx.slot)
    return (onset, duration, ctx.roles.pos_midi(pos), degree_of_pos(pos=pos))


def realize_broken_chord(ctx: RealizeCtx) -> list[RawNote]:
    """Realize one F.arpeggio run at `ctx.bar_start`, truncated at `ctx.bar_end`."""
    n = resolve_run_len(ctx=ctx)
    denom = resolve_currency(ctx=ctx)
    descending = resolve_contour(ctx=ctx) == "down"
    grain = Fraction(1, denom)
    out: list[RawNote] = []
    onset = ctx.bar_start
    for k in range(n):
        if onset >= ctx.bar_end:
            break
        step = (ctx.notes_before + k) % _ARPEGGIO_SPAN_RUNGS       # bar-continuous climbing sweep
        rung = (_ARPEGGIO_SPAN_RUNGS - 1 - step) if descending else step
        out.append(_note(ctx, onset, min(grain, ctx.bar_end - onset), rung))
        onset += grain
    return out


def cadence_arch(ctx: RealizeCtx) -> list[RawNote]:
    """The gather's FINAL bar: climb to the summit through the early beats, then descend chord-tones
    to the chord base over the last beat, so the run funnels DOWN into the low cadence register (the
    seam fix). Finest grain throughout (the drive into the close). osc-clean by construction (the
    descent rungs never repeat a climb rung two positions back at this metre)."""
    grain = Fraction(1, FINEST_DENOM)
    n_total = int((ctx.bar_end - ctx.bar_start) / grain)
    descent = max(1, n_total // ctx.metre[0])                       # the final beat descends to base
    out: list[RawNote] = []
    onset = ctx.bar_start
    for k in range(n_total):
        rung = k % _ARPEGGIO_SPAN_RUNGS if k < n_total - descent else (n_total - 1 - k)
        out.append(_note(ctx, onset, grain, rung))
        onset += grain
    return out
