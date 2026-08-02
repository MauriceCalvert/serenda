"""The spun_parallel figuration family: the spun cell as a lead figure SHADOWED in parallel 6ths --
the descending parallel-sixth sequence idiom (elaboration_rhetoric.md #3, textural contrast).

A real fortspinnung does not run one texture throughout; it reserves LOCKED parallel 3rds/6ths/10ths
for descending-fifths SEQUENCES and pre-cadential intensification (corpus: BWV925 bars 12-17, BWV928
bars 19-23), a highlight against the free-counterpoint / melody+accompaniment base. This family
supplies that highlight for a device the schedule routes here (the sequence devices).

The second voice shadows the figure a diatonic 6th on the support's side (below when the figure leads
high, above when it leads low), striking on the 8th-note grid -- HALF the running figure's density,
not every 16th (operator ear 2026-07-19: shadowing every note was "too much parallel rhythm"; the
corpus deploys parallel 6ths as a highlight, not a dense wall). A diatonic 6th is ALWAYS imperfect (a
minor or major 6th, 8-9 semitones), so the two voices form parallel 6ths with NO parallel perfects by
construction -- parallel-clean like the chordal family's root+third, needing no veto (D013/L017).
Each shadow note is co-incident with its figure note (its own short duration, no sustain), so the
lines never cross whatever the figure does between the 8ths. Everything else (seating, cell tiling,
rotation, carrier-swap, spelling, range guard) is shared with spun_gesture/spun_dialogue via
``render_spun_span`` (A007); only the second voice differs. Determinism (A005): a pure function of
the figure and the grid; no render-time RNG.
"""
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Note, Scoring
from figuration._skeleton import PosMidi
from figuration.figuration_spun_carry import EMPTY_SPUN_CARRY, SpunCarry
from figuration.figuration_spun_cell import RawNote
from figuration.figuration_spun_gesture import render_spun_span
from tracer import NULL_TRACER, Tracer

# A diatonic 6th = 5 diatonic steps between the parallel voices. A diatonic 6th is always a minor or
# major 6th (never a perfect), so a figure shadowed a diatonic 6th away moves in parallel IMPERFECT
# 6ths -- clean by construction, exactly as the chordal family pairs a root with its third.
_SIXTH: int = 5
# The parallel companion strikes only on the 8th-note grid -- half the 16th figure's density -- so the
# parallel is a lighter highlight, not a wall of parallel 16ths.
_SHADOW_GRID: Fraction = Fraction(1, 8)


def _fig_position(*, midi: int, degree: int, pos_midi: PosMidi) -> int:
    """The diatonic position of a figure note from its MIDI + degree: the position is
    ``octave * 7 + (degree - 1)`` and pos_midi maps it back to *midi*, so the octave is the one that
    reproduces *midi*. Diatonic by construction (the figure is spun in diatonic position space)."""
    base: int = degree - 1
    for octave in range(0, 12):
        pos: int = octave * 7 + base
        if pos_midi(pos) == midi:
            return pos
    assert False, (
        f"no diatonic position of degree {degree} maps to figure MIDI {midi} -- the parallel shadow "
        f"expects a diatonic figure (spun in position space); a chromatic figure note reached here")


def _seam_shift(
    *, first_pos: int, prev_pos: "int | None", prev_midi: "int | None",
    inst_low: int, inst_high: int, pos_midi: PosMidi,
) -> int:
    """Whole DIATONIC OCTAVES to shift this bar's whole shadow so it continues the line it is
    joining, rather than landing wherever the figure happens to be.

    The shadow does not choose a pitch -- it tracks the figure at a locked 6th -- so it carried no
    voice-leading state at all, and at a SPAN SEAM its first note started from the new span's
    figure with no reference to the previous span's close. Measured: four of eighteen sweep pieces
    leapt 25-26 semitones into a `spun_parallel` span, past the harpsichord's physical ceiling of
    24. The shift is chosen ONCE per bar and applied to every note in it, so the shadow's contour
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


def spin_bar_parallel(
    *, fig_notes: list[RawNote], sup_base_pos: int, fig_is_upper: bool,
    inst_low: int, inst_high: int, prev_pos: "int | None", pos_midi: PosMidi,
    prev_midi: "int | None" = None,
) -> tuple[list[RawNote], int]:
    """One bar's parallel-6ths shadow: the 8th-grid figure notes partnered a diatonic 6th on the
    SUPPORT's side (the off-8th 16ths run un-shadowed, so the parallel is lighter). Below the figure
    when it leads high, above when it leads low, so the lines never cross (L004); each shadow note is
    co-incident with its figure note (its own duration) so a held shadow can never be crossed by the
    running figure; the shadow re-octaves (still a 6th-class interval, still imperfect) only to stay
    born in the support compass. Returns the notes + the last shadow position."""
    sign: int = -1 if fig_is_upper else 1
    notes: list[RawNote] = []
    prev: "int | None" = prev_pos
    struck: list[RawNote] = [n for n in fig_notes if n[0] % _SHADOW_GRID == 0]
    shift: int = 0
    if struck:
        shift = 7 * _seam_shift(
            first_pos=_fig_position(midi=struck[0][2], degree=struck[0][3],
                                    pos_midi=pos_midi) + sign * _SIXTH,
            prev_pos=prev_pos, prev_midi=prev_midi,
            inst_low=inst_low, inst_high=inst_high, pos_midi=pos_midi)
    for onset, dur, midi, degree in fig_notes:
        if onset % _SHADOW_GRID != 0:       # a lighter parallel: strike only on the 8th grid
            continue
        fig_pos: int = _fig_position(midi=midi, degree=degree, pos_midi=pos_midi)
        pos: int = fig_pos + sign * _SIXTH + shift
        m: int = pos_midi(pos)
        while m < inst_low:                 # re-octave up into compass (still below the figure)
            pos += 7
            m = pos_midi(pos)
        while m > inst_high:                # re-octave down into compass (still above the figure)
            pos -= 7
            m = pos_midi(pos)
        notes.append((onset, dur, m, (pos % 7) + 1))
        prev = pos
    assert prev is not None, "a parallel-shadow bar has no 8th-grid figure note to shadow"
    return notes, prev


def _parallel_shadow(
    *, fig_notes: list[RawNote], base_pos: int, fig_is_upper: bool, bar_start: Fraction,
    bar_end: Fraction, metre: tuple[int, int], inst_low: int, inst_high: int,
    prev_pos: "int | None", pos_midi: PosMidi, raised_pcs: frozenset[int] = frozenset(),
    prev_fig: tuple[Note, ...] = (), prev_sup: tuple[Note, ...] = (),
    max_leap: int | None = None,   # bounded by the seam shift below, not by a candidate filter
) -> tuple[list[RawNote], int]:
    """The spun_parallel second voice: a locked parallel-6ths shadow of the figure (metre and bar
    bounds are not needed -- the shadow follows the figure's own rhythm, note for note). ``raised_pcs``
    is accepted for the shared second-voice contract but not consumed -- the shadow tracks the figure a
    6th away and inherits the figure's spelling, so it never independently drones a leading tone.
    ``prev_fig`` is accepted for the same contract and not consumed: a diatonic 6th is always
    IMPERFECT, so this family is parallel-clean by construction and has nothing for a seam veto to
    decide.

    ``prev_sup`` IS consumed, and only for its closing pitch: the shadow has no voice-leading state
    of its own, so at a span seam it needs the previous span's close to know which octave it is
    joining (`_seam_shift`). Without it four of eighteen sweep pieces opened a `spun_parallel` span
    with an unplayable 25-26 semitone leap."""
    return spin_bar_parallel(
        fig_notes=fig_notes, sup_base_pos=base_pos, fig_is_upper=fig_is_upper,
        inst_low=inst_low, inst_high=inst_high, prev_pos=prev_pos, pos_midi=pos_midi,
        prev_midi=prev_sup[-1].pitch if prev_sup else None)


def _render_spun_parallel_span(
    spec: FigurationSpec,
    scoring: Scoring,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
    spun_carry: SpunCarry = EMPTY_SPUN_CARRY,
) -> list[Note]:
    """Render one parallel span: the cell-tiled lead shadowed a diatonic 6th below (parallel 6ths)."""
    return render_spun_span(
        spec, scoring, bar_length, metre, harmonic_grid,
        second_voice=_parallel_shadow, label="SpunParallel", tracer=tracer,
        carry=spun_carry)
