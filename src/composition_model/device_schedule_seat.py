"""Seatable spun-cell selection for the device_schedule Form (finding 0163).

The Form's SPIN seats the drawn cell per bar with a seat that RESERVES the cell's reach both ways
(``register.support_seat.figure_seat``); a cell whose downward reach is too wide for the figure
voice's compass in some key/degree cannot be octave-placed and the seat aborts (~9% of seeds x keys).
This module chooses, against the REAL grid, the top-ranked kopfmotiv whose cell seats -- fixing
feasibility at the DRAW (L021), the same shape as #0164's kopfmotiv re-draw for the fortspinnung Form.

It ALSO seats the COMPANION figure (planner_authority.md S13): a device-schedule prelude carries a
per-bar figure schedule (head vs companion, drawn in the planner), and here the two cells are drawn
-- both seatable against the real grid -- and assigned per bar by splitting each ground span at its
figure-slot boundaries. A genre carrying no schedule (every non-prelude device-schedule genre) takes
the head-only path below, byte-for-byte the single-cell code.

Kept out of ``device_schedule_model`` (which already carries the model orchestration) so the new logic
lives in its own module (M008), exactly as #0164 put its seatable-subject draw in a sibling module.
"""
from __future__ import annotations

import dataclasses
import random
from fractions import Fraction

from typing import Callable

from common.domain import (
    FigurationSpec,
    GestureCell,
    HarmonicGrid,
    ResolvedBrief,
    Scoring,
)
from common.domain_owner_schedule import OwnerSchedule
from common.domain_register import RegisterFrame
from composition_model.device_schedule_cells import CELL_KIND_FIGURE, draw_cell, is_bland
from common.figure_currency import cell_currency
from composition_model.device_schedule_currency import feasible_currencies, piece_currency
from composition_model.device_schedule_geometry import recipes
from composition_model.device_schedule_shape import cell_shape, feasible_shapes, piece_shape
from planner.cell_transforms import (
    augment_cell,
    can_augment,
    can_diminish,
    diminish_cell,
)
from planner.cell_derivations import draw_derived_companion
from planner.peer_rhythm_source import serves_figure
from planner.register_spun_cell_admission import leaves_principal_room
from planner.figure_slot_schedule import (
    FIGURE_COMPANION,
    FIGURE_HEAD,
    phase_figure_slots,
)
from realizer.spun_seat import cell_seats_spans
from theory.cell_attack import attacks_every_chord
from theory.metre import bar_length


def _rederive_cell(
    spec: FigurationSpec, *, probe: GestureCell, head: GestureCell, grid: HarmonicGrid,
    bar_length: Fraction, metre: tuple[int, int],
) -> GestureCell:
    """The span's cell re-derived onto HEAD, preserving the climax diminution / terminal liquidation a
    panel carried on the PROBE -- so the density wave and closing ritard follow the piece's drawn
    currency instead of being lost when head != probe (finding 0330). A plain span (spun == probe)
    becomes head; the two transformed panels keep their transform, now on head; an unrecognised panel
    falls to head, exactly as the prior head-rule did.

    A transform the head cannot CARRY stays off its panel, which then plays the head: the duration
    vocabulary refuses it (`can_diminish` / `can_augment`), or the transformed cell would hold a note
    across a chord change in one of the panel's bars -- no attack at a chord window's start, the
    half-bar clock's re-seat rule (`theory.cell_attack`) that the drawn head is already held to
    (`cell_seats_spans`). Augmenting a long-note cell over a split bar broke it: BWV 922's figure
    doubled to 1/8 3/8 1/8 3/8 in a 2/4 liquidation left the second chord unattacked and every second
    voice with no figure to seat against (prelude_break_plan.md S5.3, B3 defect 2026-09-17). Or the
    panel is a moving-peer DIALOGUE span and an operator ruling refuses the transformed cell's
    currency in this metre (`serves_figure`, 2026-09-23): a 16th head augmented into 8ths in 3/8 is
    the texture Bach almost never writes, so that liquidation plays the head."""
    spun: "GestureCell | None" = spec.spun_cell
    if spun == probe:
        return head
    for can, transform in ((can_diminish, diminish_cell), (can_augment, augment_cell)):
        if can(cell=probe) and spun == transform(cell=probe) and can(cell=head):
            played: GestureCell = transform(cell=head)
            carried: bool = all(
                attacks_every_chord(cell=played, bar=b, bar_length=bar_length, grid=grid)
                for b in range(spec.start_bar, spec.start_bar + spec.bars))
            served: bool = serves_figure(spans=[spec], metre=metre, currency=cell_currency(played))
            return played if carried and served else head
    return head

# The two RNG streams the companion mechanism owns (A005: seed-derived, distinct from the cell,
# develop, walk and relief salts so it varies per seed without perturbing them). Kept here, with
# the mechanism, rather than in the shared model module.
_FIGURE_RNG_SALT: int = 0xF1607     # the ground's figure-schedule stream (head vs companion, S13)
_COMPANION_RNG_SALT: int = 0xC0FACE  # the companion-cell stream (a second seatable cell)


def _contour(cell: GestureCell) -> tuple[int, ...]:
    """The cell's CONTOUR: the sign of each interval, which is what the ear segments on. Two cells
    with one contour are one gesture however their step sizes differ."""
    return tuple((i > 0) - (i < 0) for i in cell.intervals)


def companion_admits(
    *, cell: GestureCell, head: GestureCell, currency: str, seats: "Callable[[GestureCell], bool]",
) -> bool:
    """Whether *cell* may be the ground's COMPANION: a cell whose CONTOUR TURNS OVER against the
    head's, at the piece's governing *currency*, that seats. Constrained AT SOURCE
    (prelude_break_plan.md A1): the draw used to PREFER the currency and then drop, silently, a
    companion drawn at another one -- so a prelude planned to alternate two figures ran one and
    nothing said so. Now the draw sees only admissible cells and refuses loudly (draw_cell's gate
    toll) when none exists.

    **Distinctness is a CONTOUR test over the OVERLAP, and that is measured, not chosen** (#0508,
    operator ruling 2026-09-21: *a second figure is required per piece*). The rule was `cell !=
    head`, a tuple inequality, and it delivered nothing: seed 1001's head `(-7, 7, -7)` drew the
    companion `(-6, 7, -7)` -- one interval nudged one step, the same gesture -- and 25 of 30 drawn
    preludes ended with both their figures in a single shape class. Bob heard one figure for
    thirty-nine of forty-one bars and he was right.

    Two candidate rules were measured and REFUTED before this one, and neither may be re-proposed:

    * **A different SHAPE class.** No derivation of a scale head changes its shape class, so the
      gate empties for 9 of motion_preludes' 37 cells and 5 of preludes' 21. A gate that can empty
      is a bug.
    * **Whole-tuple contour inequality.** Refuted by a confirming compose: it refused the
      `(-6, 7, -7)` nudge and then admitted `(-7, 7, -7, 1)` -- the head SUBDIVIDED -- because a
      length change alone makes two tuples unequal. Comparing over the overlap is the rule that
      holds.

    Non-empty by construction: `invert_cell` negates every interval, and a drawable cell has no
    repeated pitch (`_interesting`), so the inversion's contour differs at every position.

    * **THIRD REFUTATION, and it is STRUCTURAL: this rule too.** The sentence above is not merely
      a proof of non-emptiness -- it is the same fact as the rule's perceptual failure. Negating
      every interval turns the contour over at every position, so the inversion is the MAXIMALLY
      admissible companion under a contour test, and it is what guarantees the gate cannot empty.
      A blind Bob read of the landed piece described bars 7-10 -- the companion block -- as *"the
      head INVERTED... that is the entire vocabulary. Beyond that inversion and a change of pitch
      level, it does not change once in twenty-two bars"*, and ranked *"one figure, never varied"*
      the second worst fault in the piece.

      So a contour gate is guaranteed non-empty exactly BY admitting the transform the ear hears
      as the same figure upside down. **Any fourth rule of the same KIND -- any test defined purely
      over interval contour -- inherits this**, because the only transform that can guarantee a
      non-empty contour gate is the one that inverts the contour. Three refutations of the same
      kind means the AXIS is wrong, not the threshold.

      **Untested hypothesis, offered for measurement and NOT to be built on assertion:** what Bob
      reports missing may be a second RHYTHM, not a second contour -- he heard *"two interleaved
      strands at semiquaver speed"*, one undifferentiated surface. `invert_cell` and the derived
      run (`step_run`) keep the source's rhythm note for note -- as does the realizer's rosalia,
      which is how a cell is sequenced (there is no `sequence_cell`; `retrograde_cell` reverses the
      durations, a rhythm change only where they are not palindromic) -- and `_figure_slots` excludes
      the climax and liquidation panels so `diminish_cell` and `augment_cell` never touch a
      scheduled bar -- but `subdivide_cell` (which its own docstring calls the corpus-idiomatic
      rhythm enrichment) DOES change rhythm and is unexplored here (so did the written-out mordent
      `ornament_cell`, deleted at the parts core's K3, address-or-delete: no caller). Before any
      of it is built, the corpus question must be answered: **does Bach's second figure in a
      prelude differ from his first in rhythm, in note count, or only in contour?** Measured, as
      the two rules above were, not chosen."""
    n: int = min(len(cell.intervals), len(head.intervals))
    turns_over: bool = _contour(cell)[:n] != _contour(head)[:n]
    return turns_over and cell_currency(cell) == currency and seats(cell)


def _figure_slots(
    *, brief: ResolvedBrief, blocks: list[tuple[int, int, str]],
    climax: "int | None", liquidation: "int | None",
) -> dict[int, int]:
    """The per-bar figure schedule (head vs companion, planner_authority.md S13) over this piece's
    swap grounds. It is a FIGURE property -- a prelude alternates two figures over its ground -- so
    it is EMPTY unless the genre's cell is a figure, never where the cell is a SUBJECT (an invention
    develops ONE subject; a companion "second subject" would be a different, wrong claim). The
    device-schedule model is shared, so this genre gate keeps the change scoped. The climax
    (diminish) and liquidation (augment) panels are excluded so those two transforms never touch a
    scheduled bar -- and both DECLINE long blocks by construction, so the long ground is never one
    of them (S13.3).

    **Keyed on `cell_kind`, not `cell_source` (2026-08-15).** It gated on `cell_source == mined`
    while that happened to separate the prelude from the invention; when the prelude moved back onto
    the generator as a FIGURE, this silently switched the whole companion mechanism off. The
    distinction it always meant is figure-vs-subject, which is now a field of its own. The companion
    is therefore drawn from whatever source the genre declares -- a second MINED cell where the
    vocabulary is the source, a second GENERATED figure where the generator is -- because "alternate
    two figures" is a claim about the ground, not about where a figure came from."""
    if brief.cell_kind != CELL_KIND_FIGURE:
        return {}
    return phase_figure_slots(grounds=ground_sub_blocks(blocks=blocks, skip=frozenset(
        i for i in (liquidation, climax) if i is not None)))


def ground_sub_blocks(
    *, blocks: list[tuple[int, int, str]], skip: frozenset[int],
) -> list[list[tuple[int, int]]]:
    """Each swap GROUND as the list of its consecutive same-device sub-blocks `(start_bar, bars)` --
    the spine's phase-split pieces of one ground -- the *skip*ped block indices (the climax /
    liquidation panels) left out and breaking a ground where they fall."""
    out: list[list[tuple[int, int]]] = []
    open_dev: "str | None" = None
    for i, (start, bars, dev) in enumerate(blocks):
        swaps: bool = recipes().device(dev).swap_period_bars is not None
        if not swaps or i in skip:
            open_dev = None
            continue
        if open_dev == dev and out and out[-1][0][0] + sum(b for _s, b in out[-1]) == start:
            out[-1].append((start, bars))
        else:
            out.append([(start, bars)])
        open_dev = dev
    return out


def merged_grounds(
    *, blocks: list[tuple[int, int, str]], skip: frozenset[int],
) -> list[tuple[int, int]]:
    """The swap GROUNDS as `(start_bar, bars)` spans: `ground_sub_blocks` merged.

    The journey spine forces a block seam at every planned key arrival, so the 15-bar `D.trade`
    ground reaches here as three or four same-device sub-blocks; scheduled one by one, each
    restarted on the head with a fresh 4-8-bar run and the companion was rarely reached (the
    operator's five preludes: two of five; prelude break plan A1's confirming compose: two of
    five, 4-5 bars each). A key seam is not a figure seam: the figure schedule runs over the
    whole ground, so its runs cross the spine's seams as they cross any other bar line."""
    return [(sub[0][0], sum(b for _s, b in sub))
            for sub in ground_sub_blocks(blocks=blocks, skip=skip)]


def seat_spun_cell(
    *,
    brief: ResolvedBrief,
    figurations: list[FigurationSpec],
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    probe: GestureCell,
    cell_rng_salt: int,
    blocks: list[tuple[int, int, str]],
    climax: "int | None",
    liquidation: "int | None",
    owners: OwnerSchedule | None = None,
    register_frame: RegisterFrame | None = None,
) -> list[FigurationSpec]:
    """Choose the spun cell(s) so every figure seats in compass on EVERY spun bar, then carry them on
    the spans (#0163). The grid, roles and voice compasses are cell-INDEPENDENT, so the *probe*-cell
    spans already built them; here the first SEATABLE mined cell is drawn against that real grid (the
    same seed stream as the probe, so it returns the probe when the probe already seats).

    The per-bar figure SLOT schedule is derived from the block structure (``_figure_slots``): head
    vs companion over each swap ground that is not the climax/liquidation panel (planner_authority.md
    S13). When some bar is a companion bar, a SECOND seatable cell -- distinct from the head -- is
    drawn on its own stream, and each plain ground span is SPLIT at its slot boundaries so the ground
    alternates the head with the companion. With no companion bar (every non-prelude device-schedule
    genre, and a prelude whose ground was too short to schedule one) this reduces EXACTLY to the
    single-cell behaviour: the head swapped onto every spun spec when it differs from the probe, and
    the spans returned untouched when it does not. A span carrying no ``spun_cell`` (a pedal block) is
    left alone; a transformed panel (the climax diminution or the terminal liquidation,
    ``spun_cell != probe``) is never scheduled and follows the head rule."""
    figure_slots: dict[int, int] = _figure_slots(
        brief=brief, blocks=blocks, climax=climax, liquidation=liquidation)
    bl = bar_length(metre=brief.metre)

    # A cell SEATS only where it fits the compass AND, in a piece with a moving-peer dialogue span,
    # where no operator ruling refuses its currency in this metre (`serves_figure`, 2026-09-23): so
    # the currency, shape, head and companion draws all see one admissible set, and a 3/8 dialogue
    # piece never runs in 8ths. The ruling test goes first -- it is a table lookup.

    refusals: set[tuple[int, str]] = set()

    def seats(c: GestureCell) -> bool:
        return serves_figure(
            spans=figurations, metre=brief.metre, currency=cell_currency(c)) and cell_seats_spans(
            cell=c, figurations=figurations, harmonic_grid=harmonic_grid,
            scoring=scoring, bar_length=bl, on_refusal=refusals.add) and (
                register_frame is None or owners is None or all(leaves_principal_room(
                    cell=_rederive_cell(f, probe=probe, head=c, grid=harmonic_grid, bar_length=bl, metre=brief.metre),
                    spec=f, scoring=scoring, frame=register_frame, owners=owners, grid=harmonic_grid, bar_length=bl
                ) for f in figurations if f.spun_cell is not None))

    # The piece's governing currency, drawn from the FEASIBLE set (the currencies that have a seatable
    # cell for THIS piece) at Bach's rate -- never a fallback (finding 0330; the metre pattern applied
    # to currency, operator 2026-08-25). Decided HERE, where seatability is known; the probe upstream
    # is a plain structure-builder, and every span's cell is re-derived onto the drawn head below.
    feasible = feasible_currencies(brief=brief, seats=seats, metre=brief.metre)
    assert feasible, (
        f"No grid currency fits {brief.metre[0]}/{brief.metre[1]} for seed {brief.seed}. "
        + ('Narrowest figure blockers: ' + ' | '.join(note for _, note in sorted(refusals)[:4]) + '. '
           if refusals else 'No mined figure passes the metre and peer-rhythm rules. ')
        + "Choose another metre or a consort with a wider range.")
    currency = piece_currency(brief=brief, feasible=feasible)
    # The piece's figure SHAPE (arpeggio / scale / alternation / mixed), drawn among the shapes
    # feasible at that currency at the pool's own counts (device_schedule_shape) -- the operator
    # heard five pieces of one shape when it was left to the ranking (2026-09-16).
    shape: str = piece_shape(brief=brief, feasible=feasible_shapes(
        brief=brief, seats=seats, metre=brief.metre, currency=currency))
    head: GestureCell = draw_cell(
        brief=brief, rng=random.Random(brief.seed + cell_rng_salt), seats=seats,
        prefer_currency=currency, prefer=lambda c: cell_shape(c) == shape)
    companion: "GestureCell | None" = None
    if any(slot == FIGURE_COMPANION for slot in figure_slots.values()):
        # A DERIVATION of the head (prelude_break_plan.md B2, decision 7) -- inverted, run stepwise
        # in its rhythm, its tail lifted, its anchor dropped, its last note split -- drawn among the
        # ADMISSIBLE ones (`companion_admits`: distinct, at the piece's currency, seatable) on the
        # companion's own stream; an unrelated second cell is no longer drawn. Refuses loudly.
        _verb, companion = draw_derived_companion(
            head=head, rng=random.Random(brief.seed + _COMPANION_RNG_SALT),
            admits=lambda c: companion_admits(cell=c, head=head, currency=currency, seats=seats),
            prefer=lambda c: not is_bland(c))
    if companion is None:
        return [
            f if f.spun_cell is None
            else dataclasses.replace(f, spun_cell=_rederive_cell(
                f, probe=probe, head=head, grid=harmonic_grid, bar_length=bl, metre=brief.metre))
            for f in figurations
        ]
    out: list[FigurationSpec] = []
    for f in figurations:
        if f.spun_cell is None:
            out.append(f)
            continue
        if f.spun_cell != probe:   # a transformed panel (climax diminution / liquidation augment)
            out.append(dataclasses.replace(
                f, spun_cell=_rederive_cell(
                    f, probe=probe, head=head, grid=harmonic_grid, bar_length=bl,
                    metre=brief.metre)))
            continue
        out.extend(_split_by_slot(spec=f, figure_slots=figure_slots, head=head, companion=companion))
    return out


def _split_by_slot(
    *, spec: FigurationSpec, figure_slots: dict[int, int], head: GestureCell,
    companion: GestureCell,
) -> list[FigurationSpec]:
    """Split one plain (``spun_cell == probe``) ground span into maximal runs of constant figure
    slot, each carrying the head or companion cell. Every field but ``start_bar`` / ``bars`` /
    ``progression`` / ``spun_cell`` is a per-SPAN constant (the lead role, develop mode, key, family),
    so a sub-run inherits it and only its per-bar ``progression`` is sliced. A span whose bars are all
    head (or absent from the schedule -- an episode) returns a single head span."""
    n: int = spec.bars
    slots: list[int] = [
        figure_slots.get(b, FIGURE_HEAD) for b in range(spec.start_bar, spec.start_bar + n)]
    out: list[FigurationSpec] = []
    b: int = 0
    while b < n:
        slot: int = slots[b]
        run: int = 1
        while b + run < n and slots[b + run] == slot:
            run += 1
        cell: GestureCell = companion if slot == FIGURE_COMPANION else head
        out.append(dataclasses.replace(
            spec, start_bar=spec.start_bar + b, bars=run,
            progression=spec.progression[b:b + run], spun_cell=cell))
        b += run
    return out
