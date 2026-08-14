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

from common.domain import HarmonicSlot
from realizer.realize_context import RawNote, RealizeCtx
from realizer.realize_ladder import chord_tone_midi, chord_tone_pos, degree_of_pos, rungs_per_octave
from realizer.realize_resolve import FINEST_DENOM, resolve_contour, resolve_currency, resolve_run_len

# The rising arpeggio spans this many OCTAVES before resetting (S5.1). It is a bar-CONTINUOUS
# climb indexed by the bar-global note counter, so consecutive notes differ by one rung and
# two-apart notes differ by two (mod the span, never 0) -- osc-clean by construction, across
# run and grain boundaries. > 1 octave so the bar CLIMBS rather than restating a figure.
#
# EXPRESSED IN OCTAVES, not rungs, since T6. It was `_ARPEGGIO_SPAN_RUNGS = 6`, which meant
# two octaves in the OLD ladder's units (6 rungs / 3 rungs-per-octave) -- its own comment said
# "~2 octaves". D4 made the ladder's rungs-per-octave VARY (2 on a triad, 3 on a seventh) and
# left the 6, so on a triad the same count climbed 3 octaves and overshot the compass by a
# full octave. The extent is the musical fact; the rung count is derived from the live
# ladder's unit.
_ARPEGGIO_SPAN_OCTAVES: int = 2


def arpeggio_summit_offset(*, slot: HarmonicSlot) -> int:
    """The diatonic-position REACH of the arpeggio's top rung above its base -- the born-in-compass
    headroom the figure seat must reserve so the whole cascade (and the ``cadence_arch`` funnel,
    which deliberately climbs to that summit every gather-close) is born in the instrument compass.

    It is NOT a constant: the cascade climbs ``_ARPEGGIO_SPAN_OCTAVES`` octaves of the CHORD's ladder,
    and a triad and a seventh tile the octave in a different number of rungs (D4). On a 6-rung ladder
    the summit is rung 5, whose diatonic offset is 13 -- one MORE than the fixed ``_MAX_OFFSET = 12``
    the seat used to reserve, so the seat sat the arch one diatonic step below where its summit needed
    room and the summit overshot the right-hand ceiling (#0298 / #0018 born-in-compass crash). Deriving
    the reservation from the live ladder makes the seat reserve exactly what the render will reach, so
    the summit re-octaves DOWN at source rather than the pitch being clamped (L003/L025/D008)."""
    span_rungs: int = _ARPEGGIO_SPAN_OCTAVES * rungs_per_octave(slot=slot)
    return chord_tone_pos(base_pos=0, rung=span_rungs - 1, slot=slot)


def _note(ctx: RealizeCtx, onset: Fraction, duration: Fraction, rung: int) -> RawNote:
    # The MIDI is snapped to the chord's actual pitch class (#0294): an altered chord tone sounds
    # its real pitch, not the frame key's diatonic one. A no-op on a diatonic triad (byte-neutral).
    midi, pos = chord_tone_midi(
        base_pos=ctx.fig_base_pos, rung=rung, slot=ctx.slot, pos_midi=ctx.roles.pos_midi)
    return (onset, duration, midi, degree_of_pos(pos=pos))


def realize_broken_chord(ctx: RealizeCtx) -> list[RawNote]:
    """Realize one F.arpeggio run at `ctx.bar_start`, truncated at `ctx.bar_end`."""
    n = resolve_run_len(ctx=ctx)
    span_rungs = _ARPEGGIO_SPAN_OCTAVES * rungs_per_octave(slot=ctx.slot)
    denom = resolve_currency(ctx=ctx)
    descending = resolve_contour(ctx=ctx) == "down"
    grain = Fraction(1, denom)
    out: list[RawNote] = []
    onset = ctx.bar_start
    for k in range(n):
        if onset >= ctx.bar_end:
            break
        step = (ctx.notes_before + k) % span_rungs       # bar-continuous climbing sweep
        rung = (span_rungs - 1 - step) if descending else step
        out.append(_note(ctx, onset, min(grain, ctx.bar_end - onset), rung))
        onset += grain
    return out


def cadence_arch(ctx: RealizeCtx) -> list[RawNote]:
    """The gather's FINAL bar: climb to the summit through the early beats, then descend chord-tones
    to the chord base over the last beat, so the run funnels DOWN into the low cadence register (the
    seam fix). Finest grain throughout (the drive into the close). osc-clean by construction (the
    descent rungs never repeat a climb rung two positions back at this metre)."""
    grain = Fraction(1, FINEST_DENOM)
    span_rungs = _ARPEGGIO_SPAN_OCTAVES * rungs_per_octave(slot=ctx.slot)
    n_total = int((ctx.bar_end - ctx.bar_start) / grain)
    assert span_rungs >= 3, (
        f"cadence_arch needs a ladder of >= 3 rungs to turn over (summit, a skipped rung, "
        f"and somewhere to land); this chord's ladder has {span_rungs}")
    # THE FUNNEL ALWAYS REACHES THE BOTTOM (operator ruling, T6). The descent takes as many
    # notes as it needs and the climb takes the rest of the bar; the LANDING is the invariant,
    # the moment the run turns over may move and may differ by chord. The old code read
    # `descent = n_total // metre[0]` -- the last BEAT -- which was how long the funnel
    # happened to take on the root-anchored ladder, not what it was for.
    #
    # The descent walks `span_rungs - 3 ... 0`, i.e. it starts TWO rungs below the summit.
    # One below would repeat the climb's second-to-last pitch two positions back and trip
    # osc_mask -- the old ladder skipped a rung at the turn (summit 5 -> 3) and nothing said
    # so. The turn MAY leap; only osc-cleanliness and the leap floor bind there.
    descent = span_rungs - 2
    climb_len = n_total - descent
    assert climb_len >= 1, (
        f"a {n_total}-note bar cannot hold a {descent}-note descent and still climb")
    # The climb must END on the summit, which the old code got by arithmetic accident: with
    # 6 rungs and a 12-note climb, `11 % 6` happened to be 5. Nothing enforced it, and on a
    # 4-rung ladder the same expression lands on rung 3 -- the descent's first rung -- and the
    # arch collapses. Choosing the PHASE enforces it for every ladder and bar size. (Safe
    # here and nowhere else: cadence_arch's climb is bar-local, not threaded off
    # `notes_before`, so its phase is free.)
    phase = (span_rungs - climb_len) % span_rungs
    out: list[RawNote] = []
    onset = ctx.bar_start
    for k in range(n_total):
        rung = (phase + k) % span_rungs if k < climb_len else (n_total - 1 - k)
        out.append(_note(ctx, onset, grain, rung))
        onset += grain
    return out
