"""One device block's subtree in the trace (device_schedule_executor.md S8.2).

A device block node carries: the rules-in-scope, the op line, one leaf per bar (figure, lead-role,
key:chord function, figure family), and one realise leaf per FigurationSpec (family + render
counts, its children the span's line-plan lines, figure_memory.md S7.5). The per-bar harmony is spelled as a LETTER chord name -- never a roman numeral (CLAUDE.md
notation / L026; S13): ``local_key:<root-letter> <function>``, and a bar the half-bar clock splits
names both chords, ``local_key:<root> <function> | <root> <function>`` (prelude_break_plan.md B3).
"""
from __future__ import annotations

from fractions import Fraction

# The plan tree is a diagnostic surface; it spells a root through the canonical
# surface-forms module (annotation.vocab.pc_name -- sharp default, definitions.md S9),
# the SAME name the checker's report reads, so the two cannot disagree (A007). The
# annotation<-device_schedule edge is A009-permitted (neither is a LAYER_MAP layer)
# and deliberate: one spelling authority, not two (finding 0302).
from annotation.vocab import pc_name
from common.constants import (
    FIGURE_FAMILY_DIALOGUE,
    FIGURE_FAMILY_GESTURE,
    FIGURE_FAMILY_LEAPBASS,
    FIGURE_FAMILY_PEDAL,
)
from common.domain import FigurationSpec, HarmonicGrid
from common.domain_breath_plan import BreathPlan
from common.domain_formation import Formation
from device_schedule.device_schedule_contract import swap_period
from device_schedule.device_schedule_plan_tree_breath import breath_nodes
from device_schedule.device_schedule_plan_tree_op import lead_label, op_line
from device_schedule.device_schedule_recipe_types import DeviceRecipe
from common.domain_subject import GestureCell
from device_schedule.device_schedule_figure_schedule import bar_figures, cell_figure_label
from register.chord_window import bar_windows
from tracer_tree import TraceNode

# The accompaniment (second-voice) texture per figure family, surfaced so the trace shows what the
# NON-lead voice does (operator ear 2026-07-15: "no information about the accompaniment").
_ACCOMP_TEXTURE: dict[str, str] = {
    FIGURE_FAMILY_DIALOGUE: "moving peer counter-line (solved per span: chord-tone skeleton and fill, contrary)",
    FIGURE_FAMILY_GESTURE:  "held strong-beat support (one chord tone per strong beat)",
    FIGURE_FAMILY_PEDAL:    "held pedal drone (F.hold bass)",
    FIGURE_FAMILY_LEAPBASS: "leaping bass (one short chord-tone strike per beat, by leap; no hand-off)",
}

# A one-line gloss per device (the block header), so the tree reads without the spec.
_GLOSS: dict[str, str] = {
    "D.sequence.down": "spin the cell down the fifths",
    "D.sequence.up":   "spin the cell up the fifths",
    "D.trade":         "carrier-swap: the figure hands between the voices",
    "D.modulate":      "modulate a fifth, spinning on",
    # WHICH voice is tacet is drawn per piece (#0359) and stated on the op line, which can see
    # the specs; this header gloss cannot, so it names the texture alone.
    "D.solo":          "a single unaccompanied line",
    "D.pedal":         "dominant pedal (5^) -- the gather into the close",
}
# A swap device's gloss under a contract that swaps no carrier (`swap_period` None, the fixed division): the
# header must not claim a hand-over the run never makes (D003). The swap dialogue keeps `_GLOSS`'s.
_PLAIN_TRADE_GLOSS: str = "a plain run: this contract swaps no carrier"


def device_gloss(*, device: str, recipe: DeviceRecipe, contract: str) -> str:
    """The block header's one-line gloss of *device* under *contract*: `_GLOSS`'s, except a swap device whose
    carrier swap the contract zeroes, which reads as the one plain run it is."""
    if recipe.swap_period_bars is not None and swap_period(contract=contract, recipe_swap=recipe.swap_period_bars) is None:
        return _PLAIN_TRADE_GLOSS
    return _GLOSS.get(device, "")


def _chord_token(*, harmonic_grid: HarmonicGrid, bar: int, bar_length: Fraction) -> str:
    """``local_key:<root-letter> <function>`` for each chord window of *bar* -- the same source as
    the retired L2h Harmony lines, read at plan time (letter chord name, never a roman numeral)."""
    windows = bar_windows(bar=bar, bar_length=bar_length, grid=harmonic_grid)
    return f"{windows[0].slot.local_key}:" + " | ".join(
        f"{pc_name(w.slot.root_pc)} {w.slot.function}" for w in windows)


def _spec_at(figurations: tuple[FigurationSpec, ...], bar: int) -> FigurationSpec:
    """The ONE span that covers *bar*, over every span of the plan. A block is the TILING's, and a widened
    climax panel runs its spans past its own tiling block into the next one's first bars, so a block's own
    spans do not cover all its bars; the lookup used to fall back to the block's LAST span there and label
    the absorbed bars with the wrong figure, lead and family."""
    covering: list[FigurationSpec] = [s for s in figurations if s.start_bar <= bar < s.start_bar + s.bars]
    assert len(covering) == 1, (
        f"bar {bar} is covered by {len(covering)} figuration spans: the body is tiled by the spans exactly once")
    return covering[0]


def _bar_leaf(
    *, bar: int, figure: str, lead: str, prev_lead: "str | None", family: str,
    harmonic_grid: HarmonicGrid, bar_length: Fraction,
) -> TraceNode:
    token: str = _chord_token(harmonic_grid=harmonic_grid, bar=bar, bar_length=bar_length)
    hands: str = f"   (hands to {lead})" if prev_lead is not None and lead != prev_lead else ""
    return TraceNode(label=f"b{bar}  {figure}  {lead}-led  {token}  -> {family}{hands}")


def _realise_leaf(
    *, spec: FigurationSpec, counts: dict, multi: bool, voice_count: int,
) -> TraceNode:
    """The span's realise leaf from its render tally (`realizer.span_render_loop.SpanTally`): the family and the
    per-voice note counts (D003); its children are the span's line-plan lines (figure_memory.md S7.5: tree mode's
    only route to them)."""
    tally = counts.get(spec.start_bar)
    per_voice: tuple[int, ...] = tally.voices if tally is not None else tuple([0] * voice_count)
    span: str = f" /b{spec.start_bar}-{spec.start_bar + spec.bars - 1}" if multi else ""
    body: str = " / ".join(
        f"{per_voice[v] if v < len(per_voice) else 0} v{v}" for v in range(voice_count))
    lines: tuple[TraceNode, ...] = () if tally is None else tuple(TraceNode(label=line) for line in tally.lines)
    return TraceNode(label=f"realise  {spec.figure_family}{span}  {body}", children=lines)


def block_node(
    *, device: str, start: int, bars: int, recipe: DeviceRecipe,
    specs: tuple[FigurationSpec, ...], figurations: tuple[FigurationSpec, ...], from_key: str, to_key: str,
    rule_labels: tuple[str, ...], harmonic_grid: HarmonicGrid, bar_length: Fraction,
    counts: dict, voice_count: int, head: "GestureCell | None", formation: Formation, contract: str,
    breath_plan: BreathPlan,
) -> TraceNode:
    """The device block subtree: header (its gloss read under the piece's *contract*, `device_gloss`), rules,
    op, per-bar leaves, realise leaves. A spun
    bar's figure label is read off its REALISED cell against the piece's *head* (F.subject, its
    diminution/augmentation, or F.companion -- prelude_break_plan.md A1); a bar with no cell (a
    pedal) keeps the recipe's own figure. *specs* are the spans STARTING in the block (its op and realise
    leaves); each bar's leaf reads the span that COVERS it among all the plan's *figurations*, and names
    its lead part by *formation*'s word for it. A phrase breath of *breath_plan* landing in a bar is a BREATH node
    right after that bar's leaf (stage BR)."""
    rules = TraceNode(label="rules    " + "  ".join(rule_labels))
    op = TraceNode(label="op       " + op_line(recipe=recipe, specs=specs, from_key=from_key, to_key=to_key,
                                                 formation=formation))
    family: str = specs[0].figure_family if specs else ""
    # A D.solo has NO second voice -- its non-runner is seated T and the render renders the figure
    # alone (S1.4 B1) -- so naming the family's accompaniment texture here would describe a line the
    # run never renders (D003: the run's own explanation must state what it did). Say what is
    # actually absent instead.
    accomp = TraceNode(label="accomp   " + (
        "none -- the accompanying voice is tacet across this block"
        if device == "D.solo" else _ACCOMP_TEXTURE.get(family, family)))
    figures: list[str] = bar_figures(recipe=recipe, bars=bars)
    bar_nodes: list[TraceNode] = []
    prev_lead: "str | None" = None
    for i, bar in enumerate(range(start, start + bars)):
        spec: FigurationSpec = _spec_at(figurations=figurations, bar=bar)
        figure: str = (cell_figure_label(cell=spec.spun_cell, head=head, rhythm=spec.figure_rhythm)
                       if head is not None and spec.spun_cell is not None else figures[i])
        lead: str = lead_label(spec=spec, formation=formation)
        bar_nodes.append(_bar_leaf(
            bar=bar, figure=figure, lead=lead, prev_lead=prev_lead,
            family=spec.figure_family, harmonic_grid=harmonic_grid, bar_length=bar_length))
        bar_nodes.extend(breath_nodes(plan=breath_plan, bar=bar))   # stage BR: a breath right after its bar
        prev_lead = lead
    realise: list[TraceNode] = [
        _realise_leaf(spec=s, counts=counts, multi=len(specs) > 1, voice_count=voice_count)
        for s in specs]
    gloss: str = device_gloss(device=device, recipe=recipe, contract=contract)
    header: str = f"b{start}-{start + bars - 1}   {device}   {gloss}".rstrip()
    return TraceNode(label=header, children=(rules, op, accomp, *bar_nodes, *realise))
