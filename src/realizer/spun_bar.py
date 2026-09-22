"""One BAR of a spun span's figure voice: which builder draws it, and the octave it
finally sits in.

Split out of spun_gesture (M008). The span orchestrator seats the bar and
threads the second voice; the two decisions that are purely about the figure's own bar
live here:

  * WHICH per-bar builder -- a develop span rides the cell as a rosalia (the marching
    diatonic sequence), a state span rotates it round the bar's chord, and an elaborate
    span additionally breathes (a per-bar rhythm variant). Declarative dispatch (A001).
  * WHERE A CHORD CHANGES INSIDE A STATEMENT (the half-bar clock) -- the statement's tail is its
    literal continuation re-fitted onto the new chord strand by strand (`spun_refit`), never a
    statement re-opened on it (prelude_break_plan.md S5.3 B3 refit (e)).

WHICH OCTAVE was the module's second responsibility and is no longer its business at all: the
octave is the PLANNER's, named per bar as an exact register target
(``planner.figure_register_trajectory``) and read by the seat. See the note where the old
proximity repair stood.

Determinism (A005): integer arithmetic keyed on the bar index (V001); no RNG.
"""

from dataclasses import dataclass
from fractions import Fraction

from common.constants import FIGURE_OPENING_BASS
from common.domain import FigurationSpec, GestureCell, HarmonicSlot, Instrument
from realizer.realize_window import ChordWindow
from realizer.spun_cell import (
    RawNote,
    chord_snap_offsets,
    figure_opening_offset,
    rotation_anchors,
    spin_bar_figure,
)
from realizer.spun_refit import refit_tail, spanning_statement
from realizer.spun_rosalia import spin_bar_ascend, spin_bar_descend
from realizer.spun_elaboration import bar_rhythm_cell
from realizer.spun_weave import weave_quality_tones
from register.skeleton import PosMidi
from register.span_frame import fig_anchor_offset

# The develop-rosalia dispatch (A001: declarative, no if-chain): a spun_develop mode -> its
# per-bar figure builder. STATE (None) takes the rotation path below, not this table.
_ROSALIA = {"descend": spin_bar_descend, "ascend": spin_bar_ascend}


@dataclass(frozen=True)
class _BarFigure:
    """The bar's figure context every chord window's builders share: the span, the cell as it spins in
    this bar (relief applied), its reach, the figure voice, the bar's bounds, and the bar's PLANNED
    opening (``anchor_offset``, a diatonic offset above the seated root; None where the span carries
    no plan and the legacy fixed opening stands -- #0415)."""
    spec: FigurationSpec
    cell: GestureCell
    up: int
    down: int
    fig_inst: Instrument
    bar_start: Fraction
    bar_end: Fraction
    metre: tuple[int, int]
    pos_midi: PosMidi
    figure_is_bass: bool
    opens_on_root: bool
    anchor_offset: "int | None"


def _bar_fig_notes(
    *, spec: FigurationSpec, cell, fig_base: int, up: int, down: int, fig_inst,
    bar: int, bar_start: Fraction, bar_end: Fraction, metre: tuple[int, int], pos_midi,
    figure_is_bass: bool, slot: HarmonicSlot, opens_on_root: bool = False,
    window: "tuple[Fraction, Fraction] | None" = None,
    earlier: "tuple[tuple[ChordWindow, int], ...]" = (),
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
    prelude_break_plan.md S5.3 B3) -- *slot* and *fig_base* are then that window's chord and seat --
    or None for the whole bar, which is every bar of a bar-clock piece and builds exactly as before.
    A statement that STARTS inside the window opens on the window's chord; the tail of one that began
    in an EARLIER window (``earlier``: the bar's earlier windows, each with its figure seat) is that
    statement's literal continuation re-fitted onto this chord (`_refitted_tail`)."""
    # The derivation-identity pin (anchor_bar): an echo/sequence/recall keys its
    # bar-dependent decisions (rhythm relief, rotation-arch parity) off its SOURCE bar,
    # so the derivation relationship renders audibly (operator 2026-07-21). None (every
    # other genre) keys off the actual bar -- byte-identical.
    keyed_bar: int = spec.anchor_bar if spec.anchor_bar is not None else bar
    # The bar's PLANNED opening (#0415) is a register decision like its octave, so it is read by the
    # ACTUAL bar exactly as `fig_register_target` is -- not by `keyed_bar`. A bass figure and a
    # root-opening family keep the root by rule; the plan must agree, and a plan that does not is a
    # disagreement between `planner.figure_anchor_line` and `ROOT_OPENING_FAMILIES` / the family's
    # `opens_on_root`, fixed there.
    planned: "int | None" = fig_anchor_offset(spec=spec, bar=bar)
    assert planned is None or not (figure_is_bass or opens_on_root) or planned == FIGURE_OPENING_BASS, (
        f"bar {bar}: the plan opens a {'bass' if figure_is_bass else 'root-opening'} figure on "
        f"diatonic offset {planned}, not its root -- the root belongs to that figure by rule "
        f"(2026-08-05, #0329). Fix planner.figure_anchor_line / ROOT_OPENING_FAMILIES.")
    # The relief schedule is the PLANNER's, carried on the spec and read here (A005). It is keyed on
    # `keyed_bar` like every other bar-dependent decision, so a derived span still breathes with its
    # SOURCE bar and the derivation stays audible.
    bf: _BarFigure = _BarFigure(
        spec=spec, cell=(bar_rhythm_cell(cell=cell, bar=keyed_bar, relief_bars=spec.relief_bars)
                         if spec.elaborate else cell),
        up=up, down=down, fig_inst=fig_inst, bar_start=bar_start, bar_end=bar_end, metre=metre,
        pos_midi=pos_midi, figure_is_bass=figure_is_bass, opens_on_root=opens_on_root,
        anchor_offset=planned)
    fig: list[RawNote] = _raw_fig_notes(
        bf=bf, slot=slot, fig_base=fig_base, window=window, snap=spec.elaborate)
    # A window opening INSIDE a statement (a whole-bar cell, a relief-augmented half-bar cell) does not
    # re-open it: the statement's tail is its literal continuation re-fitted onto this window's chord,
    # strand by strand (`spun_refit`, prelude_break_plan.md S5.3 B3 refit (e)).
    begun: "Fraction | None" = None if window is None else spanning_statement(
        cell=bf.cell, bar_start=bar_start, onset=window[0])
    if begun is not None:
        fig = _refitted_tail(
            bf=bf, begun=begun, earlier=earlier, slot=slot, fig_base=fig_base, window=window) + fig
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


def _raw_fig_notes(
    *, bf: _BarFigure, slot: HarmonicSlot, fig_base: int,
    window: "tuple[Fraction, Fraction] | None", snap: bool,
) -> list[RawNote]:
    """The builders' notes for the statements that START inside *window* (the whole bar when None),
    seated on *slot* at *fig_base*: a develop span's rosalia, else the rotation. The strong-beat snap
    applies only where *snap* -- never to a literal continuation about to be re-fitted onto another
    chord."""
    # The planned opening is the bar's DOWNBEAT decision: it opens the bar's first chord window (the
    # whole bar on the bar clock), and a half-bar second window re-seats on its own chord at the
    # legacy opening, exactly as before. The refit of a statement crossing into that window
    # re-renders the FIRST window through here, so both renders open where the plan says.
    opening: "int | None" = (
        fig_base + bf.anchor_offset
        if bf.anchor_offset is not None and (window is None or window[0] == bf.bar_start) else None)
    rosalia = _ROSALIA.get(bf.spec.spun_develop)
    if rosalia is not None:
        # The rosalia OPENS on the same chord tone the state rotation does -- the PLANNED opening
        # where the span carries one (#0415), else the legacy third for an upper figure and root for
        # the bass (`figure_opening_offset`) -- never the bare seated root. Opening on the root made
        # every develop bar's upper figure state the root (the bare octave `FIGURE_OPENING_UPPER`
        # forbids), and on a diminished chord the cell then marched into the b5 (the 'turkish' bar
        # 6, planner_authority.md S12.6). The register lift already sits `fig_base` where the march
        # wants it; this only fixes which chord tone the first note is.
        return rosalia(
            cell=bf.cell,
            start_anchor=opening if opening is not None else fig_base + figure_opening_offset(
                figure_is_bass=bf.figure_is_bass, opens_on_root=bf.opens_on_root),
            bar_start=bf.bar_start, bar_end=bf.bar_end,
            pos_midi=bf.pos_midi, up_reach=bf.up, down_reach=bf.down,
            inst_low=bf.fig_inst.sounding_low, inst_high=bf.fig_inst.sounding_high, window=window,
        )
    # BOTH of the figure's ladders now read the BAR CHORD's own degrees rather than a triad
    # (spun_cell.chord_snap_offsets): the planner plans four-note chords, the triad set deleted
    # every seventh they planned at the strong-beat snap, and a triad-swept ROTATION could not
    # open on one at all. The rotation asks unconditionally -- a state span rotates whether or
    # not it elaborates, so there is no path on which the anchors may be triadic; on a triad the
    # derivation returns exactly {0, 2, 4} and every such span is unmoved.
    anchors = rotation_anchors(
        base_pos=fig_base, up_reach=bf.up, down_reach=bf.down,
        inst_low=bf.fig_inst.sounding_low, inst_high=bf.fig_inst.sounding_high, pos_midi=bf.pos_midi,
        figure_is_bass=bf.figure_is_bass, slot=slot, opens_on_root=bf.opens_on_root,
        opening=opening,
    )
    return spin_bar_figure(
        cell=bf.cell, anchors=anchors, base_pos=fig_base, bar_start=bf.bar_start,
        bar_end=bf.bar_end, metre=bf.metre, pos_midi=bf.pos_midi,
        snap_offsets=(
            chord_snap_offsets(slot=slot, base_pos=fig_base, pos_midi=bf.pos_midi) if snap else None),
        window=window,
    )


def _refitted_tail(
    *, bf: _BarFigure, begun: Fraction, earlier: "tuple[tuple[ChordWindow, int], ...]",
    slot: HarmonicSlot, fig_base: int, window: "tuple[Fraction, Fraction]",
) -> list[RawNote]:
    """The notes inside *window* of the statement that began at *begun*: its literal continuation on the
    chord of the EARLIER window holding its start, seated as that window seated it, re-fitted onto this
    window's chord (*slot* at *fig_base*) strand by strand (`spun_refit.refit_tail`)."""
    origin: list[tuple[ChordWindow, int]] = [
        (w, base) for w, base in earlier if w.win_start <= begun < w.win_end]
    assert len(origin) == 1, (
        f"a window at {window[0]} opens inside a statement that began at {begun}, but "
        f"{len(origin)} earlier chord windows of the bar hold that start "
        f"({[(w.win_start, w.win_end) for w, _b in earlier]}); the span orchestrator must hand every "
        f"earlier window of the bar with its seat (spun_gesture._spin_window)")
    (start_window, start_base), = origin
    stmt_end: Fraction = min(begun + sum(bf.cell.durations, Fraction(0)), bf.bar_end)
    literal: list[RawNote] = [
        n for n in _raw_fig_notes(bf=bf, slot=start_window.slot, fig_base=start_base,
                                  window=(start_window.win_start, stmt_end), snap=False)
        if window[0] <= n[0] < min(window[1], stmt_end)]
    chord: frozenset[int] = chord_snap_offsets(slot=slot, base_pos=fig_base, pos_midi=bf.pos_midi)
    return refit_tail(
        literal=literal, cell=bf.cell, stmt_start=begun, bar_start=bf.bar_start, base_pos=fig_base,
        chord_offsets=chord, snap_offsets=chord if bf.spec.elaborate else None, metre=bf.metre,
        pos_midi=bf.pos_midi, inst_low=bf.fig_inst.sounding_low, inst_high=bf.fig_inst.sounding_high)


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
