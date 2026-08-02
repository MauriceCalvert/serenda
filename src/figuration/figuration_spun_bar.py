"""One BAR of a spun span's figure voice: which builder draws it, and the octave it
finally sits in.

Split out of figuration_spun_gesture (M008). The span orchestrator seats the bar and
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

from common.domain import FigurationSpec
from figuration.figuration_spun_cell import RawNote, rotation_anchors, spin_bar_figure
from figuration.figuration_spun_rosalia import spin_bar_ascend, spin_bar_descend
from figuration.spun_elaboration import bar_rhythm_cell

# The develop-rosalia dispatch (A001: declarative, no if-chain): a spun_develop mode -> its
# per-bar figure builder. STATE (None) takes the rotation path below, not this table.
_ROSALIA = {"descend": spin_bar_descend, "ascend": spin_bar_ascend}


def _bar_fig_notes(
    *, spec: FigurationSpec, cell, fig_base: int, up: int, down: int, fig_inst,
    bar: int, bar_start: Fraction, bar_end: Fraction, metre: tuple[int, int], pos_midi,
) -> list[RawNote]:
    """One bar's figure notes. A DEVELOP span rides the cell as a rosalia (marches down/up per
    statement -- travel/develop); otherwise the cell rotates the chord (root/3rd/5th, arched by
    bar parity: odd bars sweep up, even bars down, so the figure arches bar to bar and a repeating
    harmonic sequence de-correlates) -- a STATEMENT of the head, byte-identical for spun_gesture,
    which never sets spun_develop. An ``elaborate`` span BREATHES: the cell is rhythmically varied
    per bar (periodic augmented relief) so the running figure is not a uniform ribbon
    (elaboration_rhetoric.md #4); a non-elaborate span is byte-identical (the base cell every bar)."""
    # The derivation-identity pin (anchor_bar): an echo/sequence/recall keys its
    # bar-dependent decisions (rhythm relief, rotation-arch parity) off its SOURCE bar,
    # so the derivation relationship renders audibly (operator 2026-07-21). None (every
    # other genre) keys off the actual bar -- byte-identical.
    keyed_bar: int = spec.anchor_bar if spec.anchor_bar is not None else bar
    bar_cell = bar_rhythm_cell(cell=cell, bar=keyed_bar) if spec.elaborate else cell
    rosalia = _ROSALIA.get(spec.spun_develop)
    if rosalia is not None:
        return rosalia(
            cell=bar_cell, start_anchor=fig_base, bar_start=bar_start, bar_end=bar_end,
            pos_midi=pos_midi, up_reach=up, down_reach=down,
            inst_low=fig_inst.sounding_low, inst_high=fig_inst.sounding_high,
        )
    anchors = rotation_anchors(
        base_pos=fig_base, up_reach=up, down_reach=down,
        inst_low=fig_inst.sounding_low, inst_high=fig_inst.sounding_high, pos_midi=pos_midi,
    )
    if keyed_bar % 2 == 0:
        anchors = list(reversed(anchors))
    return spin_bar_figure(
        cell=bar_cell, anchors=anchors, base_pos=fig_base, bar_start=bar_start,
        bar_end=bar_end, metre=metre, pos_midi=pos_midi, snap_strong=spec.elaborate,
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
