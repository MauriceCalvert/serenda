"""The `broken_chord` runner primitive -- F.arpeggio over a held PEDAL (recipe_driven_realizer.md S5.1).

Reached ONLY for `pedal`-family spans (`realize_plan.vm_figure_bars`): both prelude_arch and the
device schedule route the held pedal to F.arpeggio and every other span to state_subject, so every
call here is a figure over a held bass. The figure therefore RICHENS the held-pedal case directly
(operator ear, 2026-08-19):

  * ROOT INCLUDED -- the ladder is built `include_root=True`. Over a held pedal the bass sustains the
    root once, so the figure states it too: the corpus upper voice sounds the root in 99% of pedal
    regions, interval 0 the single most-played tone at 21% (authored from a WTC/organ pedal-region corpus scan; source dossier retired in the canonical.db rebuild, #0269). A triad thus sweeps
    root/3rd/5th, not the bare 3rd/5th that read as a thin oscillation; a seventh keeps 3rd/5th/7th
    (its root would wrap to a second and stop being a leap run -- chord_ladder_pos).
  * ARCH, not a period-`span_rungs` SAWTOOTH -- the bar fills with a compass-bounded triangle (climb
    to the summit, descend), so a WIDE bar is ONE traveling gesture, not a short cell looped. The old
    monotonic sweep reset every `span_rungs` notes, so a 9/8 bar looped the 4-note 3rd/5th/octave cell
    ~4x (`literal_repeat` -- why 9/8 was retired from prelude_arch). The arch's period is `2*span_rungs
    - 2` (8 on a root-inclusive triad), which no engraveable bar reaches 3 copies of. The mined
    `F.arpeggio` contour is 62% ARCH, so this realises the figure's own dominant shape; the
    monotonic-only realizer mapped `arch` to `up` and never turned around within the bar.

The arch stays osc-clean (re-DETECTs `F.arpeggio`, not `F.osc_axis`): it SKIPS one rung at each turn,
so no pitch recurs two positions back (`assert_run_realizes` / `_assert_broken_chord`) -- the same
trick `cadence_arch` uses at its single turn. Adjacent rungs are a third-or-wider apart (chord-tone
leaps, R015/PIECE_LEAP_MIN). The arch's LEADING direction ALTERNATES by bar parity (even climbs
first, odd descends first), so consecutive held bars of one chord are different streams. The arch is
also non-looping within a bar: its period is `2*span_rungs - 2` (8 on a triad), which no engraveable
bar reaches 3 copies of (24+ notes needed; the widest 9/8 bar is 18). Every pitch is an EXPLICIT
ladder position (L025); onsets go through the bar budget (R016).

The gather's FINAL bar is the `cadence_arch`: it climbs to the summit then descends chord-tones to
the chord base over the last beat, funnelling the run DOWN into the low cadence register (the seam
fix, operator/Bob 2026-07-16).
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import HarmonicSlot
from register.skeleton import key_pos_midi, root_degree_in_frame
from realizer.realize_compact_gather import compact_arch_rung, compact_climb_rung
from realizer.realize_context import RawNote, RealizeCtx
from realizer.realize_ladder import chord_tone_midi, chord_tone_pos, degree_of_pos, rungs_per_octave
from realizer.realize_resolve import FINEST_DENOM, resolve_currency, resolve_run_len
from realizer.realize_subject import realize_subject  # subject_line path (rondo_perpetuo excised)
from theory.metre import bar_length

# The pedal figure STATES the chord's root (chord_ladder_pos `include_root`): a held pedal's bass is
# not a walking root the upper figure would double, and the corpus figure sounds the root (module doc).
_PEDAL_INCLUDE_ROOT: bool = True

# The arch spans this many OCTAVES of the CHORD's (root-inclusive) ladder before turning over. > 1
# octave so the bar CLIMBS a real distance; bounded so the summit stays in the instrument compass
# (`arpeggio_summit_offset` reserves exactly the top rung's reach, #0298). EXPRESSED IN OCTAVES, not
# rungs (T6): a triad and a seventh tile the octave in a different number of rungs (D4), so the rung
# count is derived per chord from the live ladder's unit.
_ARPEGGIO_SPAN_OCTAVES: int = 2


def arpeggio_span_rungs(slot: HarmonicSlot, include_root: bool) -> int:
    """The arch's rung amplitude for this chord: `_ARPEGGIO_SPAN_OCTAVES` octaves of the ladder. A
    root-inclusive triad tiles 3 rungs/octave -> 6; a seventh (root excluded) 3 -> 6, so the summit
    reach is unchanged from the pre-root-inclusion seat (#0298)."""
    return _ARPEGGIO_SPAN_OCTAVES * rungs_per_octave(slot=slot, include_root=include_root)


def arpeggio_summit_offset(*, slot: HarmonicSlot) -> int:
    """The diatonic-position REACH of the arch's top rung above its base -- the born-in-compass
    headroom the figure seat must reserve so the whole arch (and the ``cadence_arch`` funnel, which
    climbs to that summit every gather-close) is born in the instrument compass.

    It is NOT a constant: the arch climbs ``_ARPEGGIO_SPAN_OCTAVES`` octaves of the CHORD's ladder,
    and a triad and a seventh tile the octave in a different number of rungs (D4). Deriving the
    reservation from the live ladder makes the seat reserve exactly what the render will reach, so the
    summit re-octaves DOWN at source rather than the pitch being clamped (#0298, L003/L025/D008).
    Root-inclusion leaves this unchanged: the extra rungs sit BELOW the summit, whose octave reach is
    the same (triad 11, seventh 13). Both the regular arch and the (also root-inclusive) cadence funnel
    climb to this same summit, so one reservation covers both."""
    return chord_tone_pos(
        base_pos=0, rung=arpeggio_span_rungs(slot, _PEDAL_INCLUDE_ROOT) - 1, slot=slot,
        include_root=_PEDAL_INCLUDE_ROOT)


def arpeggio_floor_lift(*, slot: HarmonicSlot, frame_key: str) -> int:
    """Sounding first rung above the conceptual root, whose own pitch may be silent."""
    base = root_degree_in_frame(slot=slot, frame_key=frame_key) - 1
    pos_midi = key_pos_midi(key=frame_key)
    floor, _ = chord_tone_midi(base_pos=base, rung=0, slot=slot, pos_midi=pos_midi,
                               include_root=_PEDAL_INCLUDE_ROOT)
    return floor - pos_midi(base)

def _arch_rung(index: int, top: int, lead_down: bool) -> int:
    """A turn-SKIPPING triangle over rungs [0, top], sampled at bar-global note `index`.

    Climbs 0..top, then repeats the unit ``[top-2, top-3, ..., 0, 2, 3, ..., top]`` (period
    ``2*top - 2``): it SKIPS one rung at each turn (top-1 at the peak, 1 at the trough), so no rung
    recurs two positions back -- the run re-DETECTs as F.arpeggio, not F.osc_axis (the exact osc_mask
    the ``broken_chord`` contract forbids). Every adjacent step is one ladder rung = a chord-tone
    third-or-wider (a LEAP run). ``lead_down`` reflects the triangle (start at the summit, descend
    first) -- the per-bar variety that keeps two held bars of one chord from being the same stream."""
    assert top >= 3, (
        f"pedal arch needs a ladder of >= 4 rungs to turn over with a skip at each end "
        f"(peak, trough, and a rung to skip at both); this chord's ladder tops out at rung {top}")
    if index <= top:                      # the opening climb to the first summit
        base = index
    else:
        period = 2 * top - 2
        m = (index - (top + 1)) % period
        base = (top - 2 - m) if m <= top - 2 else (2 + m - (top - 1))
    return (top - base) if lead_down else base


def _note(ctx: RealizeCtx, onset: Fraction, duration: Fraction, rung: int,
          include_root: bool) -> RawNote:
    # The MIDI is snapped to the chord's actual pitch class (#0294): an altered chord tone sounds
    # its real pitch. `include_root` on the regular arch (the pedal states the root); OFF on the
    # cadence funnel -- a no-op snap on a diatonic triad either way.
    midi, pos = chord_tone_midi(
        base_pos=ctx.fig_base_pos, rung=ctx.arpeggio_start + rung, slot=ctx.slot, pos_midi=ctx.roles.pos_midi,
        include_root=include_root)
    return (onset, duration, midi, degree_of_pos(pos=pos))


def _bar_leads_down(ctx: RealizeCtx) -> bool:
    """The arch's leading direction, ALTERNATING by absolute bar index: even bars climb first, odd
    bars descend first. The arch SHAPE already realises the figure's 62%-arch mined contour; this is
    a structural anti-repeat (like the octave reset it replaces), not a musical quantity -- it keeps
    two held bars of the same chord from being the identical (pitch,duration) stream, which a mined
    per-bar contour draw would leave them ~70% of the time (both climb-first). The musical facts (the
    arch, its compass, its chord tones) stay corpus/ladder-derived; only which END it starts alternates."""
    return int(ctx.bar_start / bar_length(metre=ctx.metre)) % 2 == 1  # lawcheck: L028 parity of a 0-based bar INDEX (onset/bar-length), a position count not a quantity


def realize_broken_chord(ctx: RealizeCtx) -> list[RawNote]:
    """Realize one F.arpeggio run at `ctx.bar_start`, truncated at `ctx.bar_end`, as one leg of the
    bar's compass-bounded arch -- indexed by the bar-global note counter (`ctx.notes_before`) so
    successive runs in the bar CONTINUE the same arch rather than restarting it."""
    if ctx.subject_cell is not None:
        return realize_subject(ctx)                  # s/violin-capriccio: state the subject line, not a sweep
    n = resolve_run_len(ctx=ctx)
    width = arpeggio_span_rungs(ctx.slot, _PEDAL_INCLUDE_ROOT)
    top = (ctx.arpeggio_count or width) - 1
    denom = resolve_currency(ctx=ctx)
    lead_down = _bar_leads_down(ctx)
    grain = Fraction(1, denom)
    out: list[RawNote] = []
    onset = ctx.bar_start
    for k in range(n):
        if onset >= ctx.bar_end:
            break
        index = ctx.notes_before + k
        rung = (compact_arch_rung(index=index, top=top, leads_down=lead_down)
                if top + 1 < width else _arch_rung(index, top, lead_down))
        out.append(_note(ctx, onset, min(grain, ctx.bar_end - onset), rung, _PEDAL_INCLUDE_ROOT))
        onset += grain
    return out


def cadence_arch(ctx: RealizeCtx) -> list[RawNote]:
    """The pedal span's FINAL bar: climb to the summit, then descend chord-tones to the LOW 3rd, so
    the run funnels DOWN into the low cadence register (the seam fix). Finest grain throughout (the
    drive into the close). osc-clean by construction (the descent starts two rungs below the summit,
    so no descent rung repeats a climb rung two positions back).

    ROOT-INCLUSIVE climb, but it LANDS on the low 3rd (rung 1), not the root (rung 0). Two facts pull
    in opposite directions and this resolves both: (1) the climb must be root-INCLUSIVE, because a
    root-excluded triad tiles only 2 rungs/octave -> a period-`span_rungs` climb of 4 that LOOPS in a
    wide 9/8 bar (the retired-metre defect, in the funnel this time); root-inclusion makes it a period
    of >= 6, which no engraveable bar reaches 3 copies of. (2) the LANDING must avoid the root, because
    the funnel sits at the span SEAM where the held pedal moves to the next span's root -- landing on
    the root would double the bass root an octave up and the next arch would start on the next root, so
    both move in parallel octaves across the seam (the `parallel_perfect` a naive root-inclusive funnel
    spawned). Landing on the 3rd leaves the seam to resolve by contrary motion. Root in the CLIMB is
    safe: the cadence bar's bass is the held drone (oblique motion)."""
    grain = Fraction(1, FINEST_DENOM)
    width = arpeggio_span_rungs(ctx.slot, include_root=True)
    span_rungs = ctx.arpeggio_count or width
    n_total = int((ctx.bar_end - ctx.bar_start) / grain)
    assert span_rungs >= 4, (
        f"cadence_arch needs a ladder of >= 4 rungs (climb, a skipped rung at the turn, and a "
        f"descent to the low 3rd); this chord's root-inclusive ladder has {span_rungs}")
    # THE FUNNEL ALWAYS REACHES THE BOTTOM (operator ruling, T6): it descends to the low 3rd (rung
    # _LAND), one chord tone above the root when the ladder starts on it. A rotated ladder finds its own lowest third, which does not double the moving bass
    # root at the seam. The descent walks `span_rungs-3 ... _LAND`, starting TWO rungs below the
    # summit so the turn skips a rung (summit -> summit-2) and stays osc-clean.
    land = ctx.arpeggio_land
    descent = span_rungs - 2 - land
    climb_len = n_total - descent
    assert climb_len >= 1, (
        f"a {n_total}-note bar cannot hold a {descent}-note descent and still climb")
    # The climb must END on the summit; choosing the PHASE enforces it for every ladder and bar size.
    phase = (span_rungs - climb_len) % span_rungs
    out: list[RawNote] = []
    onset = ctx.bar_start
    for k in range(n_total):
        if k >= climb_len:
            rung = (span_rungs - 3) - (k - climb_len)
        elif span_rungs < width:
            rung = compact_climb_rung(index=k, climb=climb_len, top=span_rungs - 1)
        else:
            rung = (phase + k) % span_rungs  # lawcheck: L028 rung index wraps the ladder
        out.append(_note(ctx, onset, grain, rung, include_root=True))
        onset += grain
    return out
