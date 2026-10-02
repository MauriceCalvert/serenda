"""ONE SPUN CHORD WINDOW's geometry: the span's frame, the window's seats and lane, and the ``SpunWindow`` its second
voice is handed (docs/Tier3_Design/figure_memory.md S6).

Moved out of spun_gesture (the span orchestrator that M1.2 replaced with the plan's emitter) so the geometry has one
home its readers share: the plan's fills, which build every window before any note is rendered -- fill 1 the
runner's frame (`planner.spun_runner_geometry`), fill 2 the principal's windows (`planner.spun_line_span`). It is pure
executor-layer note geometry: the planner calls it (A009's allowed direction), it never calls the planner.

- ``SpanFrame`` / ``span_frame``: a span's per-span invariants off its planned texture (the runner, its principal,
  the side between them; the parts core's K5) -- built once, so the window walk stays small.
- ``window_support_seat``: the support's root seat in a window's chord, the one shared seat rule
  (`register.support_seat.planned_support_seat`), against the window's PLANNED figure root.
- ``window_lane``: the second voice's planned lane in the window, off the lane door (S1.0 C14).
- ``window_chord``: the window's harmony as the second voice reads it, its root pin resolved (#0381).
- ``second_window``: the ``SpunWindow`` built from those, with the two seam tails and the phrase breath touching the
  window (stage BR.1: fill 1's `BreathTouch`, which the caller reads off the runner's window).

Determinism (A005): integer arithmetic over the drawn cell, the grid and the plan.
"""
from dataclasses import dataclass
from fractions import Fraction

from common.domain import FigurationSpec, GestureCell, HarmonicSlot, Instrument, Note, RootPinRule, Scoring
from common.domain_breath import BreathTouch
from common.domain_line_plan import RawNote
from common.domain_span_texture import SpanTexture
from register.chord_window import ChordWindow
from register.seat_window import cell_reach
from register.skeleton import PosMidi, key_pos_midi
from register.span_frame import texture_of
from register.support_seat import planned_support_seat
from realizer.spun_request import SpunWindow, WindowChord, WindowSeat, window_root_pin
from realizer.spun_vertical import figure_clear_midi
from theory.chord_spelling import quality_tone_pcs


@dataclass(frozen=True)
class SpanFrame:
    """A spun span's per-span invariants, built once so the window loop stays small (M008)."""
    spec: FigurationSpec
    cell: GestureCell
    texture: SpanTexture                 # the planned texture: the runner, its principal, the side (K5)
    runner_is_foundation: bool           # the runner is the formation's foundation: the figure's OPENING (S13/S18)
    pos_midi: PosMidi
    up: int
    down: int
    fig_inst: Instrument
    sup_inst: Instrument
    metre: tuple[int, int]
    opens_on_root: bool


def span_frame(*, spec: FigurationSpec, scoring: Scoring, metre: tuple[int, int], opens_on_root: bool) -> SpanFrame:
    """The span's per-span invariants off its planned texture (`register.span_frame.texture_of`): the runner, its
    principal and the side between them -- and whether the runner is the formation's foundation part, the figure's
    OPENING fact (the root, else the third). The old `figure_is_bass` spelled these two facts as one
    (nvoice_parts.md S13/S18): the opening reads the foundation, the weave and the families read the side."""
    assert spec.spun_cell is not None, (
        f"the spun span at bar {spec.start_bar} carries no cell -- the planner must draw the mined gesture and carry "
        f"it on the FigurationSpec (A005); fix the planner")
    texture: SpanTexture = texture_of(spec=spec)
    assert scoring.formation is not None, (
        f"the spun span at bar {spec.start_bar}: the figure opens on the root when its runner is the formation's "
        f"foundation part, but this scoring carries no formation; score the piece from its formation binding "
        f"(driver_scoring.scoring_from_formation)")
    runner_is_foundation: bool = texture.runner == scoring.formation.foundation()
    up, down = cell_reach(spec.spun_cell.intervals)
    return SpanFrame(
        spec=spec, cell=spec.spun_cell, texture=texture, runner_is_foundation=runner_is_foundation,
        pos_midi=key_pos_midi(spec.from_key), up=up, down=down, fig_inst=scoring.assignments[texture.runner],
        sup_inst=scoring.assignments[texture.principal], metre=metre, opens_on_root=opens_on_root)


def window_support_seat(*, frame: SpanFrame, bar: int, slot: HarmonicSlot, w: int) -> int:
    """The support's diatonic root seat in *slot*'s chord, chord window *w* of *bar*
    (`register.support_seat.planned_support_seat`: on the plan's lane, clear of the PLANNED figure root), for a span
    whose second voice SOUNDS: a D.solo's walk is TACET and has no window to seat (fill 2 plans no principal there)."""
    return planned_support_seat(
        slot=slot, spec=frame.spec, bar=bar, w=w, frame_key=frame.spec.from_key, sup_inst=frame.sup_inst)


def window_lane(*, spec: FigurationSpec, part: int, bar: int, w: int) -> tuple[int, int]:
    """The (lo, hi) of *part*'s planned LANE in chord window *w* of *bar* (`GaitVariant.lanes`, S1.0 C14). Every
    sounding spun window is laned since S1.1a (prelude_voices.md S10), so a missing door or lane is refused."""
    gv = spec.gait_variant
    assert gv is not None and gv.lanes is not None, (
        f"bar {bar} window {w}: the spun span at bar {spec.start_bar} carries "
        f"{'no gait variant' if gv is None else 'no lane door (lanes None)'}, so its second voice has no planned "
        f"lane. The genre declares `register_slice:` so the planner draws its frame, and attach_register_plan stamps "
        f"the lanes -- never render a second voice lane-less.")
    lane = gv.lanes.get(part, {}).get((bar, w))
    assert lane is not None, (
        f"bar {bar} window {w}: the second voice v{part} has no lane for the chord window it is planned in. Every spun "
        f"window is laned since S1.1a -- fix the lane stamp (attach_register_plan) and the genre's `register_slice:`")
    return lane.lo, lane.hi


def window_chord(
    *, slot: HarmonicSlot, rule: "RootPinRule | None", part: int, win_start: Fraction, bar_start: Fraction,
    metre: tuple[int, int],
) -> WindowChord:
    """The window's harmony as its second voice *part* reads it: the slot's raised naturals (an applied dominant's
    leading tone), its mandatory quality tones, its chord, and the PLANNED root statement -- the planner stamped the
    family's *rule* on the span, and this is the one place it becomes a pin (#0381; `window_root_pin`)."""
    return WindowChord(
        raised_pcs=slot.raised_natural_pcs, quality_pcs=quality_tone_pcs(chord_pcs=slot.chord_pcs, root_pc=slot.root_pc),
        chord_pcs=slot.chord_pcs, root_pin=window_root_pin(
            rule=rule, slot=slot, second_voice=part, win_start=win_start, bar_start=bar_start, metre=metre))


def second_window(
    *, frame: SpanFrame, bar: int, bar_length: Fraction, w: int, window: ChordWindow, runner_notes: list[RawNote],
    base_pos: int, tails: tuple[tuple[Note, ...], tuple[Note, ...]], breath: BreathTouch | None,
) -> SpunWindow:
    """The ``SpunWindow`` chord window *w* of *bar* hands its second voice -- the span's principal against its
    runner, seated on *base_pos* and laned, over *runner_notes* -- with *tails*, the (runner, second voice) seeds:
    each part's last notes before the window, and *breath*, the phrase breath touching it (fill 1's, off the runner's
    window at the same key; None elsewhere). The peer's rhythm is the dialogue's to bind (``peer`` None here)."""
    texture: SpanTexture = frame.texture
    bar_start: Fraction = (bar - 1) * bar_length
    return SpunWindow(
        part=texture.principal, runner=texture.runner, key=(bar, w), bounds=(window.win_start, window.win_end),
        bar_span=(bar_start, bar * bar_length), metre=frame.metre, runner_notes=tuple(runner_notes),
        runner_above=texture.runner_above,
        clear_midi=figure_clear_midi(fig_notes=runner_notes, fig_is_upper=texture.runner_above),
        seat=WindowSeat(base_pos=base_pos, compass=(frame.sup_inst.sounding_low, frame.sup_inst.sounding_high),
                        pos_midi=frame.pos_midi, lane=window_lane(spec=frame.spec, part=texture.principal, bar=bar, w=w)),
        chord=window_chord(slot=window.slot, rule=frame.spec.root_pin, part=texture.principal,
                           win_start=window.win_start, bar_start=bar_start, metre=frame.metre),
        peer=None, prev_runner=tails[0], prev_second=tails[1], breath=breath, bass=None)
