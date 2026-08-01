"""One BAR of a spun span's figure voice: which builder draws it, and the octave it
finally sits in.

Split out of figuration_spun_gesture (M008). The span orchestrator seats the bar and
threads the second voice; the two decisions that are purely about the figure's own bar
live here:

  * WHICH per-bar builder -- a develop span rides the cell as a rosalia (the marching
    diatonic sequence), a state span rotates it round the bar's chord, and an elaborate
    span additionally breathes (a per-bar rhythm variant). Declarative dispatch (A001).
  * WHICH OCTAVE -- a rigid whole-octave shift toward the previous bar's close, so the
    figure register threads across bar and span seams instead of re-opening two octaves
    away (finding 0175).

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


def _thread_bar_octave(
    *, fig_notes: list[RawNote], prev_last_midi: int | None, inst_low: int, inst_high: int,
) -> list[RawNote]:
    """Octave-shift a bar's WHOLE figure toward *prev_last_midi* so the seam leap (the previous
    bar's last figure note -> this bar's first) is at most an octave -- a continuous figure-register
    thread (finding 0175). The support voice already threads (its prev_pos + _SUPPORT_BAND); the
    figure had neither thread nor band, so a bar that swept low was followed by one re-opening high
    (a >2-octave leap at the bar/span seam). The shift is a RIGID whole-octave transposition
    (+12 semitones == +7 diatonic positions, degree-preserving), so the cell's shape, rhythm and
    harmony are untouched -- only the octave the bar sits in moves; it is bounded to keep the whole
    bar born in compass. Deterministic (A005): integer arithmetic, no RNG. prev_last_midi None
    (a span's first bar today) leaves the bar unshifted -- its natural seat is the opening reference."""
    if prev_last_midi is None or not fig_notes:
        return fig_notes
    first_midi: int = fig_notes[0][2]
    lo: int = min(m for _o, _d, m, _g in fig_notes)
    hi: int = max(m for _o, _d, m, _g in fig_notes)
    diff: int = prev_last_midi - first_midi
    # nearest whole octave (round half away from zero); // floors, so truncate toward zero by sign
    k_ideal: int = (diff + 6) // 12 if diff >= 0 else -((-diff + 6) // 12)
    k_min: int = -((lo - inst_low) // 12)                        # ceil((inst_low - lo)/12)
    k_max: int = (inst_high - hi) // 12                          # floor((inst_high - hi)/12)
    if k_min > k_max:                                            # bar taller than compass (born-in guard)
        return fig_notes
    k: int = max(k_min, min(k_max, k_ideal))
    if k == 0:
        return fig_notes
    shift: int = 12 * k
    return [(o, d, m + shift, g) for o, d, m, g in fig_notes]
