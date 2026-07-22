"""One device block's subtree in the trace (device_schedule_executor.md S8.2).

A device block node carries: the rules-in-scope, the op line, one leaf per bar (figure, lead-role,
key:chord function, figure family), and one realise leaf per FigurationSpec (family + render
counts). The per-bar harmony is spelled as a LETTER chord name -- never a roman numeral (CLAUDE.md
notation / L026; S13): ``local_key:<root-letter> <function>``.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid
from device_schedule.plan_tree_op import op_line
from device_schedule.recipe_types import DeviceRecipe
from device_schedule.figure_schedule import bar_figures
from output.pitch_letters import LETTERS, NATURAL_PC
from theory.grid_harmony import slot_at
from tracer_tree import TraceNode

# The accompaniment (second-voice) texture per figure family, surfaced so the trace shows what the
# NON-lead voice does (operator ear 2026-07-15: "no information about the accompaniment").
_ACCOMP_TEXTURE: dict[str, str] = {
    "spun_dialogue": "moving peer counter-line (8th-note, varied rhythm, contrary motion)",
    "spun_gesture":  "held strong-beat support (one chord tone per strong beat)",
    "pedal":         "held pedal drone (F.hold bass)",
}

# A one-line gloss per device (the block header), so the tree reads without the spec.
_GLOSS: dict[str, str] = {
    "D.sequence.down": "spin the cell down the fifths",
    "D.sequence.up":   "spin the cell up the fifths",
    "D.trade":         "carrier-swap: the figure hands between the voices",
    "D.modulate":      "modulate a fifth, spinning on",
    "D.solo":          "a single unaccompanied line (bass tacet)",
    "D.pedal":         "dominant pedal (5^) -- the gather into the close",
}


def _pc_name(pc: int) -> str:
    """A pitch class as a note letter, sharp-spelled (L026 internal default). Diatonic body roots
    land on natural letters (C, F, B, ...); a raised root shows a '#'. Naturals are matched FIRST
    across every letter, so pc 5 spells F (not E#, whose sharp check would otherwise win)."""
    for letter in LETTERS:
        if NATURAL_PC[letter] == pc:
            return letter
    for letter in LETTERS:
        if (NATURAL_PC[letter] + 1) % 12 == pc:
            return f"{letter}#"
    return f"pc{pc}"


def _chord_token(*, harmonic_grid: HarmonicGrid, onset: Fraction) -> str:
    """``local_key:<root-letter> <function>`` at *onset* -- the same source as the retired L2h
    Harmony lines, read at plan time (letter chord name, never a roman numeral)."""
    slot = slot_at(grid=harmonic_grid, onset=onset)
    return f"{slot.local_key}:{_pc_name(slot.root_pc)} {slot.function}"


def _spec_at(specs: tuple[FigurationSpec, ...], bar: int) -> FigurationSpec:
    for s in specs:
        if s.start_bar <= bar < s.start_bar + s.bars:
            return s
    return specs[-1]


def _bar_leaf(
    *, bar: int, figure: str, lead: str, prev_lead: "str | None", family: str,
    harmonic_grid: HarmonicGrid, bar_length: Fraction,
) -> TraceNode:
    token: str = _chord_token(harmonic_grid=harmonic_grid, onset=(bar - 1) * bar_length)
    hands: str = f"   (hands to {lead})" if prev_lead is not None and lead != prev_lead else ""
    return TraceNode(label=f"b{bar}  {figure}  {lead}-led  {token}  -> {family}{hands}")


def _realise_leaf(
    *, spec: FigurationSpec, counts: dict, multi: bool, voice_count: int,
) -> TraceNode:
    per_voice: tuple[int, ...] = counts.get(spec.start_bar, tuple([0] * voice_count))
    span: str = f" /b{spec.start_bar}-{spec.start_bar + spec.bars - 1}" if multi else ""
    body: str = " / ".join(
        f"{per_voice[v] if v < len(per_voice) else 0} v{v}" for v in range(voice_count))
    return TraceNode(label=f"realise  {spec.figure_family}{span}  {body}")


def block_node(
    *, device: str, start: int, bars: int, recipe: DeviceRecipe,
    specs: tuple[FigurationSpec, ...], from_key: str, to_key: str,
    rule_labels: tuple[str, ...], harmonic_grid: HarmonicGrid, bar_length: Fraction,
    counts: dict, voice_count: int,
) -> TraceNode:
    """The device block subtree: header, rules, op, per-bar leaves, realise leaves."""
    rules = TraceNode(label="rules    " + "  ".join(rule_labels))
    op = TraceNode(label="op       " + op_line(recipe=recipe, specs=specs, from_key=from_key, to_key=to_key))
    family: str = specs[0].figure_family if specs else ""
    accomp = TraceNode(label="accomp   " + _ACCOMP_TEXTURE.get(family, family))
    figures: list[str] = bar_figures(recipe=recipe, bars=bars)
    bar_nodes: list[TraceNode] = []
    prev_lead: "str | None" = None
    for i, bar in enumerate(range(start, start + bars)):
        spec: FigurationSpec = _spec_at(specs=specs, bar=bar)
        bar_nodes.append(_bar_leaf(
            bar=bar, figure=figures[i], lead=spec.lead_role, prev_lead=prev_lead,
            family=spec.figure_family, harmonic_grid=harmonic_grid, bar_length=bar_length))
        prev_lead = spec.lead_role
    realise: list[TraceNode] = [
        _realise_leaf(spec=s, counts=counts, multi=len(specs) > 1, voice_count=voice_count)
        for s in specs]
    header: str = f"b{start}-{start + bars - 1}   {device}   {_GLOSS.get(device, '')}".rstrip()
    return TraceNode(label=header, children=(rules, op, accomp, *bar_nodes, *realise))
