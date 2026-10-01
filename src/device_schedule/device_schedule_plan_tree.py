"""Build the .trace as one indented tree (device_schedule_executor.md S8).

Pure ``build_plan_tree(inputs) -> TraceNode`` from the frozen plan + the render tally: root PIECE
line, then GRAMMAR / WALK / KEY leaves, one subtree per tiled device block, and the D.close block.
Built by the model in render_body (S13: with counts already known) and handed to the tracer's
``trace_tree`` port. No RNG, no music knowledge past the block/op helpers (A006/A008).
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from common.domain import CadenceSpec, FigurationSpec, HarmonicGrid, ResolvedBrief
from common.domain_formation import Formation
from common.domain_owner_schedule import OwnerSchedule
from device_schedule.device_schedule_device_rules import global_rules, phase_rules, picardy_active
from device_schedule.device_schedule_plan_tree_block import block_node
from device_schedule.device_schedule_plan_tree_break import break_node, clock_node, figure_node
from device_schedule.device_schedule_plan_tree_texture import texture_node
from device_schedule.device_schedule_recipe_types import Recipes
from planner.break_plan import BreakPlan
from planner.key_planner import is_major, key_at_bar
from tracer_tree import TraceNode

_DOT: str = "\u00b7"   # the middle-dot separator (L019: escape, not the literal glyph)


@dataclass(frozen=True)
class TreeInputs:
    """Everything build_plan_tree needs (the brief is the source object, M001c)."""
    brief:         ResolvedBrief
    recipes:       Recipes
    total_bars:    int
    n_pieces:      int
    r_effective:   float
    chain:         tuple[str, ...]
    blocks:        tuple[tuple[int, int, str], ...]
    figurations:   tuple[FigurationSpec, ...]
    key_journey:   tuple[tuple[int, str], ...]
    harmonic_grid: HarmonicGrid
    cadence:       CadenceSpec
    counts:        dict
    voice_count:   int
    bar_length:    Fraction
    break_plan:    BreakPlan          # the drawn form events (prelude_break_plan.md); empty off a grammar
    owner_schedule: "OwnerSchedule | None"  # the plan's owner schedule, read by texture_node
    formation:     Formation          # the piece's formation: its words for the parts the leaves name


def build_plan_tree(*, inputs: TreeInputs) -> TraceNode:
    """The whole trace tree root."""
    children: list[TraceNode] = [_grammar_node(inputs), _walk_node(inputs), _key_node(inputs),
                                 figure_node(inputs), break_node(inputs), texture_node(inputs)]
    clock: "TraceNode | None" = clock_node(inputs)
    if clock is not None:
        children.append(clock)
    intro: "TraceNode | None" = _intro_node(inputs)
    if intro is not None:
        children.append(intro)
    children.extend(_body_nodes(inputs))
    children.append(_close_node(inputs))
    return TraceNode(label=_root_label(inputs), children=tuple(children))


def _intro_node(i: TreeInputs) -> "TraceNode | None":
    """The opening head -- any figuration BEFORE the first tiled device block -- surfaced so the
    tree accounts for every bar (D003): a minim-rest anacrusis then a descending quaver tetrachord,
    then the spin engages."""
    if not i.blocks:
        return None
    first_block: int = min(s for s, _b, _d in i.blocks)
    intro = [f for f in sorted(i.figurations, key=lambda f: f.start_bar) if f.start_bar < first_block]
    if not intro:
        return None
    end: int = intro[-1].start_bar + intro[-1].bars - 1
    span: str = f"bar {intro[0].start_bar}" if intro[0].start_bar == end else f"bars {intro[0].start_bar}-{end}"
    return TraceNode(
        label=f"INTRO    minim-rest anacrusis + quaver descent ({intro[0].figure_family}, {span})")


def _root_label(i: TreeInputs) -> str:
    key: str = i.brief.home_key
    minor: bool = not is_major(key=key)
    root: str = key[:-1] if minor and key.endswith("m") else key
    metre: str = f"{i.brief.metre[0]}/{i.brief.metre[1]}"
    return (f"PIECE  {i.brief.schedule_type}  {root} {'minor' if minor else 'major'}  {metre}  "
            f"tempo={i.brief.tempo_bpm}  bars={i.total_bars}  seed={i.brief.seed}")


def _grammar_node(i: TreeInputs) -> TraceNode:
    return TraceNode(
        label=f"GRAMMAR  {i.brief.schedule_type}.yaml ({i.n_pieces} pieces)  + base_recipes.yaml")


def _walk_node(i: TreeInputs) -> TraceNode:
    mold: str = f"  mold={i.brief.schedule_mold}" if i.brief.schedule_mold is not None else ""
    chain: str = f" {_DOT} ".join(i.chain)
    # The LENGTH driver: a requested --bars runs the length-targeted walk (the seed varies content,
    # the request fixes length); with no request length is EMERGENT from the R knob.
    length: str = (
        f"target={i.brief.schedule_bars}b" if i.brief.schedule_bars is not None
        else f"R={i.r_effective:.2f}")
    return TraceNode(
        label=f"WALK     {length}  lambda={i.brief.schedule_lambda:g}{mold}  ->  {chain}")


def _key_node(i: TreeInputs) -> TraceNode:
    stations: str = "  ".join(f"{k}@{b}" for b, k in i.key_journey)
    note: str = ("(continuous_flow: one final PAC, no interior cadence)"
                 if i.brief.continuous_flow else "(interior journey)")
    return TraceNode(label=f"KEY      {stations}   {note}")


def _body_nodes(i: TreeInputs) -> list[TraceNode]:
    labels: tuple[str, ...] = tuple(f"{r.name}{r.scope.label()}" for r in global_rules(i.recipes))
    # The piece's HEAD cell: the first spun span's, in bar order -- the ground opens on the head
    # (figure_slot_schedule.plan_figure_runs), so the per-bar figure labels are read against it.
    head = next((f.spun_cell for f in sorted(i.figurations, key=lambda f: f.start_bar)
                 if f.spun_cell is not None), None)
    out: list[TraceNode] = []
    for start, bars, dev in i.blocks:
        specs: tuple[FigurationSpec, ...] = tuple(sorted(
            (f for f in i.figurations if start <= f.start_bar < start + bars),
            key=lambda f: f.start_bar))
        to_key: str = key_at_bar(key_journey=list(i.key_journey), bar=start)
        from_key: str = (key_at_bar(key_journey=list(i.key_journey), bar=start - 1)
                         if start > 1 else to_key)
        out.append(block_node(
            device=dev, start=start, bars=bars, recipe=i.recipes.device(dev), specs=specs,
            figurations=tuple(i.figurations),
            from_key=from_key, to_key=to_key, rule_labels=labels, harmonic_grid=i.harmonic_grid,
            bar_length=i.bar_length, counts=i.counts, voice_count=i.voice_count, head=head,
            formation=i.formation, contract=i.brief.contract))
    return out


def _close_node(i: TreeInputs) -> TraceNode:
    c: CadenceSpec = i.cadence
    cstart, cend = c.bar - c.bars + 1, c.bar
    minor: bool = not is_major(key=i.brief.home_key)
    active: str = "active" if picardy_active(is_minor=minor) else f"inactive: {'minor' if minor else 'major'}"
    labels: str = "  ".join(f"{r.name}{r.scope.label()}" for r in phase_rules(i.recipes, phase="close"))
    rules = TraceNode(label=f"rules    {labels}  (minor only -- {active})")
    tells = TraceNode(label=f"tells    {_tells_line(c)}")
    realise = TraceNode(label=f"realise  cadence  bars {cstart}-{cend}")
    # The V->I PAC is the piece's ending gesture (the plagal IV->I tag was removed, operator ear
    # 2026-07-15): no figuration follows the close.
    return TraceNode(
        label=f"b{cstart}-{cend}   D.close   final PAC (home {i.brief.home_key})",
        children=(rules, tells, realise))


def _tells_line(c: CadenceSpec) -> str:
    parts: list[str] = ([f"suspension-{c.suspension}"] if c.suspension else []) + list(c.tells)
    return f" {_DOT} ".join(parts) if parts else "(none)"
