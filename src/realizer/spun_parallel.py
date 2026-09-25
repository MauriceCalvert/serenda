"""The spun_parallel figuration family: the spun cell as a lead figure SHADOWED in parallel 6ths --
the descending parallel-sixth sequence idiom (elaboration_rhetoric.md #3, textural contrast).

A real fortspinnung does not run one texture throughout; it reserves LOCKED parallel 3rds/6ths/10ths
for descending-fifths SEQUENCES and pre-cadential intensification (corpus: BWV925 bars 12-17, BWV928
bars 19-23), a highlight against the free-counterpoint / melody+accompaniment base. This family
supplies that highlight for a device the schedule routes here (the sequence devices).

The second voice shadows the figure a diatonic 6th on the support's side (below when the figure leads
high, above when it leads low), striking at HALF the running figure's density -- every other figure
note (operator ear 2026-07-19: shadowing every note was "too much parallel rhythm"; the corpus
deploys parallel 6ths as a highlight, not a dense wall). Half the figure's OWN grain, not an absolute
8th: a 16th figure strikes the 8th grid as before, but a coarser 8th-note figure (a D.sequence
rosalia) is thinned to the quarter grid rather than doubled note-for-note (operator ear 2026-08-24:
bars 45-47 "ugly parallel motion", the absolute-8th rule having doubled every note of an 8th-figure
bar). A diatonic 6th is ALWAYS imperfect (a minor or major 6th, 8-9 semitones), so the two voices
form parallel 6ths with NO parallel perfects by construction -- parallel-clean like the chordal
family's root+third, needing no veto (D013/L017). Each shadow note is co-incident with its figure
note (its own short duration, no sustain), so the lines never cross whatever the figure does between
the strikes. Everything else (seating, cell tiling,
rotation, carrier-swap, spelling, range guard) is shared with spun_gesture/spun_dialogue via
``render_spun_span`` (A007); only the second voice differs. Determinism (A005): a pure function of
the figure and the grid; no render-time RNG.
"""
from fractions import Fraction

from common.constants import CHROMATIC_RAISE_SEMITONES
from common.domain import FigurationSpec, HarmonicGrid, Scoring
from register.skeleton import PosMidi
from realizer.spun_carry import EMPTY_SPUN_CARRY, SpunCarry
from realizer.spun_cell import RawNote
from realizer.spun_gesture import render_spun_span
from realizer.spun_weave import figure_position
from realizer.spun_request import SecondVoiceRequest, SpunSpanRender
from tracer import NULL_TRACER, Tracer

# A diatonic 6th = 5 diatonic steps between the parallel voices. A diatonic 6th is always a minor or
# major 6th (never a perfect), so a figure shadowed a diatonic 6th away moves in parallel IMPERFECT
# 6ths -- clean by construction, exactly as the chordal family pairs a root with its third.
_SIXTH: int = 5
# The emission spelling pass (grid_harmony_spelling.spell_line) raises a note a SEMITONE when its pc
# is in its slot's raised-natural set (an applied-dominant leading tone), AFTER this seat has placed
# it -- so a shadow note seated on the instrument ceiling whose pc is raised would overshoot the
# compass by one (the spun_parallel crash: the shadow, unlike the figure voice's summit_headroom
# #0207, reserved none). Reserve exactly this raise so such a note re-octaves down instead. The
# constant is now CHROMATIC_RAISE_SEMITONES in common.constants_figuration (register_authority S10
# L002 promotion) -- one value shared with the register frame's window reserve.
# The parallel companion strikes at HALF the figure's OWN onset density -- every other figure note --
# so the parallel is a lighter highlight, not a wall (operator ear 2026-07-19: shadowing every note
# was "too much parallel rhythm"). This is the figure's grain doubled, NOT an absolute 8th: a 16th
# figure still strikes the 8th grid (byte-identical), but a coarser figure -- an 8th-note sequence bar
# like a D.sequence rosalia -- is thinned to the quarter grid rather than shadowed note-for-note. The
# absolute-8th rule doubled every note of such a bar (operator ear 2026-08-24: bars 45-47 "ugly
# parallel motion, not idiomatic"), because the density mitigation had assumed a 16th figure.
_SHADOW_DENSITY_DIVISOR: int = 2


def _shadow_period(fig_notes: list["RawNote"]) -> Fraction:
    """The onset spacing the shadow strikes on: the figure's own grain doubled, so the shadow is HALF
    the figure's density at any subdivision. Grain is the smallest gap between consecutive DISTINCT
    figure onsets; a bar with fewer than two onsets has no grain, and every note is struck (period 0)."""
    onsets: list[Fraction] = sorted({n[0] for n in fig_notes})
    if len(onsets) < 2:
        return Fraction(0)
    grain: Fraction = min(b - a for a, b in zip(onsets, onsets[1:]))
    return grain * _SHADOW_DENSITY_DIVISOR


def _on_shadow_grid(onset: Fraction, base: Fraction, period: Fraction) -> bool:
    """Whether *onset* is a shadow strike: bar-relative to *base* (the bar's first figure onset) so the
    phase is stable however the bar is seated. Period 0 (a one-note bar) strikes every note."""
    return period == 0 or (onset - base) % period == 0  # lawcheck: L028 modulo of whole-note onsets by a whole-note period, one time unit


def _seam_shift(
    *, first_pos: int, prev_pos: "int | None", prev_midi: "int | None",
    inst_low: int, inst_high: int, pos_midi: PosMidi,
) -> int:
    """Whole DIATONIC OCTAVES to shift this bar's whole shadow so it continues the line it is
    joining, rather than landing wherever the figure happens to be.

    The shadow does not choose a pitch -- it tracks the figure at a locked 6th -- so it carried no
    voice-leading state at all, and at a SPAN SEAM its first note started from the new span's
    figure with no reference to the previous span's close. Measured: four of eighteen sweep pieces
    leapt 25-26 semitones into a `spun_parallel` span -- a jagged register discontinuity. The shift
    joins the shadow to the nearest octave of the line it continues. The shift is chosen ONCE per
    bar and applied to every note in it, so the shadow's contour
    inside the bar is untouched -- it follows the figure exactly as before, an octave elsewhere.

    Reference point: the previous shadow note within the span, else the previous SPAN's closing
    second-voice note (the SpunCarry, finding 0177). With neither -- the piece's first shadow bar
    -- there is nothing to join and the shift is zero."""
    anchor: "int | None" = (
        pos_midi(prev_pos) if prev_pos is not None else prev_midi)
    if anchor is None:
        return 0
    best: int = 0
    for octaves in (-2, -1, 0, 1, 2):
        m: int = pos_midi(first_pos + 7 * octaves)
        if m < inst_low or m > inst_high:
            continue
        if abs(m - anchor) < abs(pos_midi(first_pos + 7 * best) - anchor):
            best = octaves
    return best


def _seat_shadow(
    *, pos: int, fig_midi: int, fig_is_upper: bool, inst_low: int, ceiling: int,
    pos_midi: PosMidi,
) -> int:
    """Re-octave the shadow position into compass, then onto its own SIDE of the concurrent figure
    note (L004). The per-bar seam shift is an octave count applied to every note, so where the
    figure DROPS it can flip the 6th-below into a 3rd-ABOVE and cross (Bb/22 b22: shadow F4 over
    soprano D4). The interval class (6th <-> 3rd) is preserved; a note already in compass and
    on-side is untouched, so the seam shift stands wherever it already sits right."""
    while pos_midi(pos) < inst_low:                     # up into compass
        pos += 7
    while pos_midi(pos) > ceiling:                       # down into compass
        pos -= 7
    while fig_is_upper and pos_midi(pos) >= fig_midi and pos_midi(pos - 7) >= inst_low:
        pos -= 7                                         # shadow below the figure it leads high
    while not fig_is_upper and pos_midi(pos) <= fig_midi and pos_midi(pos + 7) <= ceiling:
        pos += 7                                         # shadow above the figure it leads low
    return pos


def spin_bar_parallel(
    *, fig_notes: list[RawNote], sup_base_pos: int, fig_is_upper: bool,
    inst_low: int, inst_high: int, prev_pos: "int | None", pos_midi: PosMidi,
    prev_midi: "int | None" = None, raised_pcs: frozenset[int] = frozenset(),
) -> tuple[list[RawNote], int]:
    """One bar's parallel-6ths shadow: every-other figure note (half the figure's grain) partnered a
    diatonic 6th on the SUPPORT's side (the off-grid figure notes run un-shadowed, so the parallel is
    lighter). Below the figure
    when it leads high, above when it leads low, so the lines never cross (L004); each shadow note is
    co-incident with its figure note (its own duration) so a held shadow can never be crossed by the
    running figure; the shadow re-octaves (still a 6th-class interval, still imperfect) only to stay
    born in the support compass. Returns the notes + the last shadow position.

    ``raised_pcs`` are the slot's raised-natural pitch classes: a shadow note whose pc is one of them
    is raised a semitone at emission, so its ceiling is lowered by that semitone here (default empty
    -- byte-identical -- so a shadow that lands on the compass top and is then raised re-octaves down
    instead of overshooting it)."""
    sign: int = -1 if fig_is_upper else 1
    notes: list[RawNote] = []
    prev: "int | None" = prev_pos
    period: Fraction = _shadow_period(fig_notes)
    base: Fraction = min((n[0] for n in fig_notes), default=Fraction(0))
    struck: list[RawNote] = [n for n in fig_notes if _on_shadow_grid(n[0], base, period)]
    shift: int = 0
    if struck:
        shift = 7 * _seam_shift(
            first_pos=figure_position(midi=struck[0][2], degree=struck[0][3],
                                    pos_midi=pos_midi) + sign * _SIXTH,
            prev_pos=prev_pos, prev_midi=prev_midi,
            inst_low=inst_low, inst_high=inst_high, pos_midi=pos_midi)
    for onset, dur, midi, degree in fig_notes:
        if not _on_shadow_grid(onset, base, period):   # a lighter parallel: half the figure's grain
            continue
        fig_pos: int = figure_position(midi=midi, degree=degree, pos_midi=pos_midi)
        pos: int = fig_pos + sign * _SIXTH + shift
        # A diatonic octave (+-7 positions) preserves the pc, so whether emission will raise this
        # note is fixed here: reserve the raise's semitone in the ceiling for a raised pc.
        ceiling: int = inst_high - (
            CHROMATIC_RAISE_SEMITONES if (pos_midi(pos) % 12) in raised_pcs else 0)  # lawcheck: L028 pitch-class wrap
        pos = _seat_shadow(
            pos=pos, fig_midi=midi, fig_is_upper=fig_is_upper, inst_low=inst_low,
            ceiling=ceiling, pos_midi=pos_midi)
        notes.append((onset, dur, pos_midi(pos), (pos % 7) + 1))
        prev = pos
    assert prev is not None, "a parallel-shadow bar has no on-grid figure note to shadow"
    return notes, prev


def _parallel_shadow(req: SecondVoiceRequest) -> tuple[list[RawNote], int]:
    """The spun_parallel second voice: a locked parallel-6ths shadow of the figure. Most of the
    request goes unread here, and each omission is a property of this texture rather than an
    oversight. ``metre`` / ``bar_start`` / ``bar_end``: the shadow follows the figure's own rhythm,
    note for note, so it needs no beat grid. ``raised_pcs`` is read only to RESERVE CEILING HEADROOM:
    the shadow never independently drones a leading tone, but its own note is still raised a semitone
    at emission if its pc is a raised natural, so a shadow seated on the compass ceiling must reserve
    that semitone or it overshoots when raised (the spun_parallel crash).
    ``prev_fig``: a diatonic 6th is always IMPERFECT, so this family is parallel-clean by
    construction and has nothing for a seam veto to decide.

    ``prev_sup`` IS consumed, and only for its closing pitch: the shadow has no voice-leading state
    of its own, so at a span seam it needs the previous span's close to know which octave it is
    joining (`_seam_shift`). Without it four of eighteen sweep pieces opened a `spun_parallel` span
    with a jagged 25-26 semitone register jump."""
    return spin_bar_parallel(
        fig_notes=req.fig_notes, sup_base_pos=req.base_pos, fig_is_upper=req.fig_is_upper,
        inst_low=req.inst_low, inst_high=req.inst_high, prev_pos=req.prev_pos,
        pos_midi=req.pos_midi, raised_pcs=req.raised_pcs,
        prev_midi=req.prev_sup[-1].pitch if req.prev_sup else None)


def _render_spun_parallel_span(
    *,
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    seed_pos: int | None,
    tracer: Tracer = NULL_TRACER,
    spun_carry: SpunCarry = EMPTY_SPUN_CARRY,
) -> SpunSpanRender:
    """Render one parallel span: the cell-tiled lead shadowed a diatonic 6th below (parallel 6ths).

    The lead figure OPENS ON THE ROOT (``opens_on_root=True``), not the third an ordinary upper
    figure opens on: shadowed a 6th below, a root-opening lead spells a FIRST-INVERSION 6th (root
    on top, third below) so the ROOT sounds -- the {3rd,5th} pair a third-opening lead+shadow spells
    leaves the root unstated (#0329). The bare octave the third-opening guards against cannot arise
    here (a 6th below the root is the third, never a doubled root), so the override is safe for this
    family alone."""
    return render_spun_span(
        spec=spec, scoring=scoring, bar_length=bar_length, metre=metre, harmonic_grid=harmonic_grid,
        second_voice=_parallel_shadow, seed_pos=seed_pos, label="SpunParallel", tracer=tracer,
        carry=spun_carry, opens_on_root=True)
