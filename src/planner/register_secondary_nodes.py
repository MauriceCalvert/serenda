"""The JOINT SECONDARY NODES of the register DP (stage KB3.8a.2, `output/nvoice_parts/kb3/design_kb38a_rev.md`
revision c): the harvested S2.12 node shape (`prelude_voices_s2_plan.md` S2.12; `nvoice_parts_build.md` S5), re-keyed
by PART. A span that seats a sounding SECONDARY (N >= 3; planned by `planner.texture_secondary`, KB3.6a) is scripted
here, after the co-run pin (`register_script_costs_spans.build_dp_spans`), so the register plan keeps the texture's
presence (`register_presence`).

**Shape.** Each bar of such a span becomes one DPSpan per CHORD WINDOW (`register.chord_window.bar_windows`,
`DPSpan.chord_window`): w=0 is the principal's own node (`figuration_bars`' -- its candidates, its apex and A1 hooks)
with the secondary joined, both free; at w>=1 the principal is CARRIED (its candidates w=0's, pinned equal by the edge,
`free_voices` the secondary alone), so its cost and seams are unchanged and its later windows stay
`with_later_windows`' derivation. A bar of one window is its w=0 node alone. The runner is never a node voice.

**Members** (S4.5 "Secondaries"): every MIDI pitch inside the secondary's Instrument whose pitch class is in the
window's chord and is no raised pc, inside the part's member band (`RegisterFrame.member_band`, KB3.8a.1); the member
window is a point (m, m). The node's home seat for the secondary is its seat target (`SeatRole.target`: the drawn
frame home, KB3.6a; S2.11's arcs are a later stage). An empty member set is refused naming the band (L030).
**Rows** `planner.register_companion_rows` / `planner.register_companion_alloc`; **edges**
`planner.register_companion_edges`.

Refused here, by name, until their stage: a span seating two secondaries (KB4), and a PEDAL span's secondary -- S2.10's
pedal runner seat and lanes, which its runner rows read, are not harvested yet. Pure; no RNG.
"""
from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, HarmonicSlot, Scoring
from common.domain_model_parts import PITCH_CLASSES
from common.domain_register import RegisterFrame
from planner.register_companion_alloc import allocated, holdability_row, span_reach
from planner.register_companion_edges import Sound, as_admissible, companion_edge_rows
from planner.register_companion_rows import companion_rows
from planner.register_later_windows import derived_principal_seat
from planner.register_principal_clearance import compose_admissible
from planner.register_script_costs import DPSpan
from playability.playability_reach_model import InstrumentReach
from register.chord_window import bar_windows
from register.span_frame import texture_of


@dataclass(frozen=True)
class _Span:
    """What every node of one span reads (the body's reach read once per span: `span_reach` reads a file)."""
    spec: FigurationSpec
    part: int
    frame: RegisterFrame
    scoring: Scoring
    reach: InstrumentReach | None


def expand_secondaries(*, spans: list[DPSpan], figurations: list[FigurationSpec], frame: RegisterFrame,
                       scoring: Scoring, grid: HarmonicGrid, bar_length: Fraction) -> list[DPSpan]:
    """*spans* with every bar of a span seating a sounding secondary replaced by its joint nodes (module docstring);
    every other node as it came, so a two-part plan comes back unchanged."""
    nodes: dict[int, DPSpan] = {s.bars[0]: s for s in spans}
    joint: dict[int, list[DPSpan]] = {}
    last_sound: dict[int, Sound] = {}
    for fg in sorted(figurations, key=lambda f: f.start_bar):
        seated = sorted(texture_of(spec=fg).sounding_secondaries)
        if not seated:
            continue
        assert len(seated) == 1 and fg.spun_cell is not None, (
            f"register secondaries (L030): the span at bar {fg.start_bar} seats sounding secondaries {seated} on a "
            f"{'spun' if fg.spun_cell is not None else 'PEDAL'} span -- one secondary per spun span is KB3's (two are "
            f"KB4's), and a pedal span's secondary waits for S2.10's pedal runner seat and lanes")
        span = _Span(spec=fg, part=seated[0], frame=frame, scoring=scoring,
                     reach=span_reach(spec=fg, scoring=scoring))
        for bar in range(fg.start_bar, fg.start_bar + fg.bars):
            joint[bar], last_sound[bar] = _bar_nodes(span=span, node=nodes[bar], bar=bar, grid=grid,
                                                     bar_length=bar_length, prev_sound=last_sound.get(bar - 1))
    return [n for s in spans for n in joint.get(s.bars[0], [s])]


def _bar_nodes(*, span: _Span, node: DPSpan, bar: int, grid: HarmonicGrid, bar_length: Fraction,
               prev_sound: Sound | None) -> tuple[list[DPSpan], Sound]:
    """One bar's joint nodes, one per chord window. The principal's own rows (its apex and A1) bind at EVERY window
    -- they read the principal alone, so a later window never admits a seat its w=0 refused, and a later window's
    refusal names the rows that refused it, never a transition."""
    texture = texture_of(spec=span.spec)
    principal, part = texture.principal, span.part
    assert node.voices == (principal,) and node.edge_admissible is None, (
        f"register secondaries: bar {bar}'s node seats {node.voices} (edge hook {node.edge_admissible}), not the walk "
        f"v{principal} alone -- the secondary joins the node `figuration_bars` builds, once")
    target = next(s.target for s in texture.seats if s.part == part)
    own = [node.admissible] if node.admissible is not None else []
    out: list[DPSpan] = []
    for w, window in enumerate(bar_windows(bar=bar, bar_length=bar_length, grid=grid)):
        members = member_seats(part=part, frame=span.frame, scoring=span.scoring, slot=window.slot, bar=bar, w=w)
        sounding = _principal_sounding(span=span, bar=bar, w=w, slot=window.slot)
        sound = _sound_map(principal=principal, part=part, sounding=sounding)
        rows = compose_admissible(
            companion_rows(spec=span.spec, part=part, bar=bar, w=w, frame=span.frame, scoring=span.scoring,
                           sounding=sounding),
            holdability_row(spec=span.spec, part=part, bar=bar, w=w, reach=span.reach, sounding=sounding))
        edges = companion_edge_rows(principal=principal, part=part, carried=w > 0, sound=sound, prev_sound=prev_sound,
                                    tag=f"v{part} bar {bar} w{w}")
        out.append(replace(
            node, voices=tuple(sorted((principal, part))), candidates={**node.candidates, part: members},
            home_seat={**node.home_seat, part: target}, window={**node.window, part: {m: (m, m) for m in members}},
            admissible=compose_admissible(*own, allocated(others=rows, spec=span.spec, part=part, bar=bar, w=w,
                                                          members=members, scoring=span.scoring, sounding=sounding)),
            edge_admissible=as_admissible(edges), edge_rows=edges, free_voices=None if w == 0 else (part,),
            chord_window=w, secondaries=(part,)))
        prev_sound = sound
    return out, prev_sound


def member_seats(*, part: int, frame: RegisterFrame, scoring: Scoring, slot: HarmonicSlot, bar: int,
                 w: int) -> tuple[int, ...]:
    """Secondary *part*'s member seats in one chord window (module docstring), refused when there are none (L030)."""
    inst = scoring.assignments[part]
    assert part in frame.member_band, (
        f"register secondaries: the frame states no member band for v{part} ({sorted(frame.member_band)}) -- a "
        f"three-part frame is drawn from a 3-row artefact, which states one per row (KB3.8a.1)")
    lo, hi = frame.member_band[part]
    raised = {(pc + 1) % PITCH_CLASSES for pc in slot.raised_natural_pcs}
    members = tuple(m for m in range(inst.sounding_low, inst.sounding_high + 1)
                    if lo <= m <= hi and m % PITCH_CLASSES in slot.chord_pcs - raised)
    assert members, (
        f"register secondaries (L030): v{part} has NO member seat in bar {bar} window {w}: chord pcs "
        f"{sorted(slot.chord_pcs)} (raised {sorted(raised)}) inside its band [{lo:.1f}, {hi:.1f}] and its compass "
        f"[{inst.sounding_low}, {inst.sounding_high}] -- refuse the plan, never seat outside the band")
    return members


def _principal_sounding(*, span: _Span, bar: int, w: int, slot: HarmonicSlot) -> Callable[[int], int]:
    """The principal's sounding seat in window *w* from its node seat: the seat at w=0, fill 2's derived seat later."""
    if w == 0:
        return lambda seat: seat
    return lambda seat: derived_principal_seat(spec=span.spec, bar=bar, w=w, slot=slot, scoring=span.scoring,
                                               w0_seat=seat)


def _sound_map(*, principal: int, part: int, sounding: Callable[[int], int]) -> Sound:
    return lambda seats: {principal: sounding(seats[principal]), part: seats[part]}
