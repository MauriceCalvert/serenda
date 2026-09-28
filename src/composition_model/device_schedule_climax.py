"""The far-point CLIMAX panel of a device-schedule body: which block carries it, how wide it is,
and what its harmony does.

Split out of ``device_schedule_model`` (M008): the model orchestrates the whole body, and the
climax panel is one cohesive concern -- the mined diminution-wave law (`planner.climax_placement`
answers WHERE), the sustain that gives a lone far-point arrival room to crest (#0207 phase 2), and
the descending-fifths motion that keeps the widened panel from padding into a literal repeat. The
placement and the sustain are a pure function of the tiling and the drawn cell and run BEFORE the
body walk, reading no root; the panel's root rewrite (`sequence_climax_panel`) is a pure function of
the walked roots and that settled tiling and runs AFTER it (#0527:
`device_schedule_sounding_roots.plan_body_roots`, so the walk plans against the final tiling). No
RNG (A005).
"""
from __future__ import annotations

from common.constants import DESCENDING_FIFTH_STEP, DIATONIC_DEGREE_COUNT
from common.domain import GestureCell
from planner.cell_transforms import augment_cell, can_augment, can_diminish, diminish_cell
from planner.climax_placement import climax_block, liquidation_block, widen_climax_panel

# ONE descending fifth on the 7-note diatonic circle, in 1-based degree space:
# next = ((degree - 1 + STEP) % DEGREES) + 1, so I->IV->vii->iii->vi->ii->V->I. It is the
# falling-fifths root motion `D.sequence.down` states as its identity, applied here to the
# widened climax panel's progression so the far-point harmony genuinely MOVES rather than
# holding the arrival key. The step is the shared descending-fifths primitive (finding 0305).


def transform_block_cell(
    *, index: int, climax: "int | None", liquidation: "int | None", probe: GestureCell,
    peer_carries_lift: bool, far_point: bool, block_rests_a_voice: bool = False,
) -> GestureCell:
    """The cell a block spins: the DIMINISHED probe at the climax panel (the density wave), the
    AUGMENTED probe at the terminal liquidation (the closing density ritard), and the plain probe
    everywhere else. The transform is applied HERE, in the planner, so the renderer never reaches up
    into the transform vocabulary; `liquidation` cannot equal `climax` (a climax ends by 0.75 of the
    span), so the order of the tests is immaterial.

    **Only a FAR-POINT climax diminishes** (*far_point*: the panel was placed by the no-grammar
    default, `plan_and_sustain_climax`). A drawn SWELL's panel keeps the probe (prelude_break_plan.md
    A3 REVISED, 2026-09-25): Bach's swells hold the running note value -- five of the six mined ones
    -- and no prelude diminishes its figure mid-piece; the 32nd panel it made was an operator-named
    fault. The panel keeps its place, width and fifths motion; its density event (a second voice
    running a figure of its own) is not built. The diminution below is kept for the far-point path,
    dormant today because every device-schedule genre's schedule type ships a break grammar.

    **The diminution is DECLINED where the peer already carries the lift** (2026-08-15). The
    motion_preludes dossier states the far-point break devices as ALTERNATIVES, not a stack: of the
    two density-arch members, 1076 breaks by SUBDIVISION (triplet -> 16th -> 32nd) and 1088 by
    DENSITY + register migration at a constant 16th currency -- "1076 shares the density-arch shell
    but breaks by subdivision, not migration". Three of the slice's four analysed movements hold ONE
    fastest currency end to end and have no rhythmic seam at all. A piece states one break device;
    firing both puts two intensifications on the same bar and spends 32nds the slice mostly does not
    ask for (the standing "32nds sparingly" complaint).

    `peer_carries_lift` is the block's OWN texture, not its genre: a `spun_dialogue` block has a
    moving peer carrying the piece's drawn rising density trajectory (`peer_rhythm_source`), so its
    far point is already intensified and the subdivision wave would double it. A block whose second
    voice is a HELD support has no such carrier -- the diminution is then the only intensifier the
    engine can state there, and it stands. The panel itself is untouched either way: its mined
    4-bar width, its sustain and its descending-fifths motion (#0207 phase 2) are the climax; only
    the currency halving is conditional.

    **The AUGMENTATION is declined by the same rule, for the ritard** (#0344). `liquidation_block`
    is always the LAST walked block, and the walk may put `D.solo` there -- a block whose non-runner
    (the bass, on a soprano-led solo) is seated T and never rendered (S1.4 B1). The mined contract the
    augment serves is a DENSITY collapse of 2-5x into the close, and a solo block already delivers one
    by going from two sounding voices to one. Stacking the augment on top collapses it twice: `prelude
    Bb/22` fell from six eighths a bar to three bare crotchets with no bass under them, which the
    operator's ear rejected as "completely out of place". The solo keeps the running figure and states
    the ritard by its own tacet, so the contract is honoured once rather than twice -- exactly the
    alternatives-not-a-stack reasoning above, applied to the other end of the arch."""
    if index == liquidation:
        return probe if block_rests_a_voice else augment_cell(cell=probe)
    if index == climax and far_point and not peer_carries_lift:
        return diminish_cell(cell=probe)
    return probe


def _descending_fifth(*, degree: int) -> int:
    """The diatonic degree one fifth below *degree* (1-based), the falling-fifths circle step."""
    return ((degree - 1 + DESCENDING_FIFTH_STEP) % DIATONIC_DEGREE_COUNT) + 1


def _sequence_climax_panel(
    *, body_roots: tuple[int, ...], panel: tuple[int, int, str], body_start: int,
) -> tuple[int, ...]:
    """Make the climax panel's harmony MOVE every bar: wherever a panel bar repeats its predecessor's
    root degree, step it one fifth down (a real falling-fifths motion). Every other root is left
    exactly as the phrase plan drew it.

    A WIDENED far point pads into a literal repeat only where its roots do NOT move -- the phrase plan
    holds the far key, so the panel's arrival bar recurs (the far region reads e.g. `7 7 2 5`), and a
    repeated root re-seats the diminished cell AND its suspension support to identical pitches (#0207
    phase 2's sustained-panel cut). Breaking exactly the repeat, rather than overwriting the whole
    panel with a synthetic circle, is what the fix needs and no more: it guarantees the chord moves
    every bar (both voices vary by construction) while perturbing the piece's register trajectory the
    least -- a full rewrite swings the downstream running-figure register enough to tip a piece that
    already sits at the compass ceiling over it (#0298 / #0018). The step down a fifth is the idiomatic
    far-point fortspinnung motion."""
    start, bars, _dev = panel
    roots: list[int] = list(body_roots)
    anchor_idx: int = start - body_start
    for k in range(1, bars):
        if roots[anchor_idx + k] == roots[anchor_idx + k - 1]:
            roots[anchor_idx + k] = _descending_fifth(degree=roots[anchor_idx + k - 1])
    return tuple(roots)


def sequence_climax_panel(
    *, body_roots: tuple[int, ...], blocks: list[tuple[int, int, str]], climax: "int | None",
) -> tuple[int, ...]:
    """The body's roots with the climax panel's repeats broken (`_sequence_climax_panel`), or unchanged
    with no panel. Runs AFTER the walk, over the tiling the walk planned against (#0527: the tiling is
    settled before the walk so the walk can read the families the grid passes fire on); under the
    one-root-per-bar body it has nothing to break, because the walk never plans one root twice."""
    if climax is None:
        return body_roots
    return _sequence_climax_panel(body_roots=body_roots, panel=blocks[climax], body_start=blocks[0][0])


def plan_and_sustain_climax(
    *, blocks: list[tuple[int, int, str]], probe, key_journey: list[tuple[int, str]],
    home: str, total_bars: int,
) -> tuple[list[tuple[int, int, str]], "int | None", "int | None"]:
    """Place and sustain the far-point climax and the terminal liquidation, returning the (re-tiled
    blocks, climax index, liquidation index); the panel's harmony is `sequence_climax_panel`'s, after
    the walk.

    THE DIMINUTION WAVE at the tonal far point (the slice's mined climax law -- NOT the motion
    preludes': their swells hold the running note value, so a drawn swell never diminishes;
    prelude_break_plan.md A3 REVISED). One block's cell spins
    at half its durations, so the surface currency halves for that panel and returns -- one of the
    three interchangeable devices the corpus places at or just after the far point, and the only one
    this engine can state. `can_diminish` is the vocabulary guard (a cell already at the grid unit
    cannot halve without off-grid values); refusing it leaves the piece at one uniform currency, which
    is what most of the fifteen inventions do.

    THE TERMINAL LIQUIDATION, the slice's one universal contract (15/15): the final bars collapse in
    density (2-5x to the minimum) so the sole cadence is audible as texture before harmony -- a DENSITY
    ritard, the augmented cell. `liquidation` is tested first: a climax cannot also be the close (the
    mined climax ends by 0.75 of the span), so it can never reach the last block.

    SUSTAIN + MOVE (#0207 phase 2): the shipped preludes walk tiles the far point as a lone 1-2 bar
    `D.modulate` arrival, too short for any tension carrier to crest. Widen it to a held panel, then
    (after the body walk, `sequence_climax_panel`) step any repeated panel root a fifth down so the
    harmony moves every bar -- the root-cause fix for the literal repeat a widened static-root panel
    produces (see `_sequence_climax_panel`)."""
    climax: "int | None" = (
        climax_block(blocks=blocks, key_journey=key_journey, home=home, total_bars=total_bars)
        if can_diminish(cell=probe) else None
    )
    return sustain_climax(blocks=blocks, probe=probe, key_journey=key_journey, climax=climax)


def sustain_climax(
    *, blocks: list[tuple[int, int, str]], probe, key_journey: list[tuple[int, str]],
    climax: "int | None",
) -> tuple[list[tuple[int, int, str]], "int | None", "int | None"]:
    """The sustain half for a GIVEN climax block (None: no panel): the terminal liquidation and the
    widened panel (its descending-fifths motion is `sequence_climax_panel`'s, after the walk). Shared
    with the break plan (device_schedule_break), which chooses the climax as a drawn SWELL at the block
    nearest the swell's mined crest (operator decision 6) rather than at the far point -- a panel that
    never diminishes (A3 REVISED)."""
    liquidation: "int | None" = (
        liquidation_block(blocks=blocks) if can_augment(cell=probe) else None
    )
    blocks = widen_climax_panel(
        blocks=blocks, climax=climax, liquidation=liquidation, key_journey=key_journey)
    return blocks, climax, liquidation
