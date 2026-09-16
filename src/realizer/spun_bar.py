"""One BAR of a spun span's figure voice: which builder draws it, and the octave it
finally sits in.

Split out of spun_gesture (M008). The span orchestrator seats the bar and
threads the second voice; the two decisions that are purely about the figure's own bar
live here:

  * WHICH per-bar builder -- a develop span rides the cell as a rosalia (the marching
    diatonic sequence), a state span rotates it round the bar's chord, and an elaborate
    span additionally breathes (a per-bar rhythm variant). Declarative dispatch (A001).

WHICH OCTAVE was the module's second responsibility and is no longer its business at all: the
octave is the PLANNER's, named per bar as an exact register target
(``planner.figure_register_trajectory``) and read by the seat. See the note where the old
proximity repair stood.

Determinism (A005): integer arithmetic keyed on the bar index (V001); no RNG.
"""

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicSlot
from realizer.spun_cell import (
    RawNote,
    chord_snap_offsets,
    figure_opening_offset,
    rotation_anchors,
    spin_bar_figure,
)
from realizer.spun_rosalia import spin_bar_ascend, spin_bar_descend
from realizer.spun_elaboration import bar_rhythm_cell
from realizer.spun_weave import weave_quality_tones

# The develop-rosalia dispatch (A001: declarative, no if-chain): a spun_develop mode -> its
# per-bar figure builder. STATE (None) takes the rotation path below, not this table.
_ROSALIA = {"descend": spin_bar_descend, "ascend": spin_bar_ascend}


def _bar_fig_notes(
    *, spec: FigurationSpec, cell, fig_base: int, up: int, down: int, fig_inst,
    bar: int, bar_start: Fraction, bar_end: Fraction, metre: tuple[int, int], pos_midi,
    figure_is_bass: bool, slot: HarmonicSlot, opens_on_root: bool = False,
    window: "tuple[Fraction, Fraction] | None" = None,
) -> list[RawNote]:
    """One bar's figure notes. A DEVELOP span rides the cell as a rosalia (marches down/up per
    statement -- travel/develop); otherwise the cell rotates the chord (root/3rd/5th) -- a
    STATEMENT of the head. An ``elaborate`` span BREATHES: the cell is rhythmically varied per bar
    (periodic augmented relief) so the running figure is not a uniform ribbon
    (elaboration_rhetoric.md #4); a non-elaborate span states the base cell every bar.

    **The even-bar anchor REVERSAL is deleted (operator ruling 2026-08-03), and it was never
    Bach.** It was authored at `9beecbd7` (2026-07-12) to close one audition blemish: the SPIN
    emitted bars 5-9 verbatim as bars 10-14, because `STATIONS_SPIN`'s seven descending-fifths
    stations re-tiled every 5 bars and a recurring station landed on the same parity. Flipping the
    anchor list on even bars de-correlated that. The stations it de-correlated were deleted by the
    harmonic-grammar campaign's step 3, so the rule outlived its cause.

    And it was never only a de-correlator. Reversing the list is a within-bar arch ONLY when the
    bar fits at least as many cell statements as there are anchors -- then it re-orders one fixed
    SET and the bar's register content is unchanged. When fewer fit, it selects a different SUBSET:
    at one statement per bar the whole bar sits on the LOWEST anchor on odd bars and the HIGHEST on
    even ones. 18 of 18 `wtc_prelude` sweep pieces were in that regime, so the figure took a
    root-INDEPENDENT +-7-9 semitone jolt on every barline, flipping sign on 0.881 of them. That is
    what made the campaign's step-4 register test read as refuted on this genre; with the reversal
    gone the emitted per-bar move falls 7.83 -> 2.00, onto the planned seat and onto Bach's 2.46.

    What the reversal was MASKING is now visible rather than jittered away, which is the point
    (D008: fix at source, never hide): a non-elaborate span states one invariant cell per chord,
    so a repeated root is a repeated BAR. `prelude_fortspinnung` does not have that problem because
    it is `elaborate` and `bar_rhythm_cell` varies each bar's rhythm -- variation that costs no
    register. The arch has no such variation, and that is the real defect the parity trick hid.

    ``window`` is one CHORD WINDOW of the bar when its harmony changes inside it (the half-bar clock,
    prelude_break_plan.md S5.3 B3) -- *slot* and *fig_base* are then that window's chord and seat,
    and both builders re-seat the cell there -- or None for the whole bar, which is every bar of a
    bar-clock piece and builds exactly as before."""
    # The derivation-identity pin (anchor_bar): an echo/sequence/recall keys its
    # bar-dependent decisions (rhythm relief, rotation-arch parity) off its SOURCE bar,
    # so the derivation relationship renders audibly (operator 2026-07-21). None (every
    # other genre) keys off the actual bar -- byte-identical.
    keyed_bar: int = spec.anchor_bar if spec.anchor_bar is not None else bar
    # The relief schedule is the PLANNER's, carried on the spec and read here (A005). It is keyed on
    # `keyed_bar` like every other bar-dependent decision, so a derived span still breathes with its
    # SOURCE bar and the derivation stays audible.
    bar_cell = (bar_rhythm_cell(cell=cell, bar=keyed_bar, relief_bars=spec.relief_bars)
                if spec.elaborate else cell)
    rosalia = _ROSALIA.get(spec.spun_develop)
    if rosalia is not None:
        # The rosalia OPENS on the same chord tone the state rotation does -- the third for an upper
        # figure, the root for the bass (`figure_opening_offset`) -- not the bare seated root. Opening
        # on the root made every develop bar's upper figure state the root (the bare octave
        # `_UPPER_FIGURE_OPENING` forbids), and on a diminished chord the cell then marched into the
        # b5 (the 'turkish' bar 6, planner_authority.md S12.6). The register lift already sits
        # `fig_base` where the march wants it; this only fixes which chord tone the first note is.
        fig = rosalia(
            cell=bar_cell,
            start_anchor=fig_base + figure_opening_offset(
                figure_is_bass=figure_is_bass, opens_on_root=opens_on_root),
            bar_start=bar_start, bar_end=bar_end,
            pos_midi=pos_midi, up_reach=up, down_reach=down,
            inst_low=fig_inst.sounding_low, inst_high=fig_inst.sounding_high, window=window,
        )
    else:
        # BOTH of the figure's ladders now read the BAR CHORD's own degrees rather than a triad
        # (spun_cell.chord_snap_offsets): the planner plans four-note chords, the triad set deleted
        # every seventh they planned at the strong-beat snap, and a triad-swept ROTATION could not
        # open on one at all. The rotation asks unconditionally -- a state span rotates whether or
        # not it elaborates, so there is no path on which the anchors may be triadic; on a triad the
        # derivation returns exactly {0, 2, 4} and every such span is unmoved.
        anchors = rotation_anchors(
            base_pos=fig_base, up_reach=up, down_reach=down,
            inst_low=fig_inst.sounding_low, inst_high=fig_inst.sounding_high, pos_midi=pos_midi,
            figure_is_bass=figure_is_bass, slot=slot, opens_on_root=opens_on_root,
        )
        fig = spin_bar_figure(
            cell=bar_cell, anchors=anchors, base_pos=fig_base, bar_start=bar_start,
            bar_end=bar_end, metre=metre, pos_midi=pos_midi,
            snap_offsets=(
                chord_snap_offsets(slot=slot, base_pos=fig_base, pos_midi=pos_midi)
                if spec.elaborate else None),
            window=window,
        )
    if not spec.elaborate:
        # The weave is device_schedule scope (`elaborate`, root_pin.md Stage 3), the same seam
        # that gates the strong-beat snap above and the second voice's quality bias: a
        # non-elaborate genre keeps its byte-identical figure.
        return fig
    # The slot's owed quality tones (a seventh, a dim/aug fifth) take one WEAK figure onset
    # each, BEFORE the second voice seats against these notes -- statement by construction,
    # never a post-checker repair (spun_weave, root_pin.md Stage 3).
    return weave_quality_tones(
        notes=fig, slot=slot, base_pos=fig_base, metre=metre, pos_midi=pos_midi,
        figure_is_bass=figure_is_bass,
        inst_low=fig_inst.sounding_low, inst_high=fig_inst.sounding_high,
    )


# ``_thread_bar_octave`` lived here: it measured the gap to the previous bar's closing pitch in
# whole octaves and transposed the whole bar by that many, to keep the figure's register from
# re-opening two octaves away (finding #0175). It broke all four clauses of L025 in nine lines
# -- proximity, prior pitch, register bounds, a place_near equivalent -- and it was an illegal
# fixer besides (CLAUDE.md: "any function that 'fixes' things is illegal; fix at source").
# DELETED (#0229, operator ruling 2026-08-01: "the repair IS the root cause"). The continuity it
# faked from rendered pitches is now stated by the planner before a note exists, as an exact
# per-bar octave (``planner.figure_register_trajectory``), read through the seat's own
# ``fig_register_target``. ``workflow/tools/lawcheck/check_l025`` was written against this
# function by name and must now report this module clean.
