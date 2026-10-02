"""Fill 2's walk over ONE spun span (docs/Tier3_Design/figure_memory.md S4.1, S4.2, S6): the span's chord windows as
its principal sees them, and G over them.

Each window is a `SpunWindow` built once (`realizer.spun_window.second_window`) over the window's PLANNED runner notes
(fill 1's door, fixed input), its support seated by the one seat rule against the PLANNED figure root
(`spun_window.window_support_seat`, S3.4) and handed its two SEEDS -- each part's last notes before it, in natural
pitches: the previous window's inside the span (`_tails`), the previous spun span's close at the span's first
window (`span_seeds`). A window's seeds include the principal's own previous window, which G has just planned, so
the walk goes window by window: each window is one `greedy_line` call whose adapter RESUMES at the ranker state G
left (`_Resumed`), and the span's layers are then one chain -- the family's adapter on every layer, the reset at the
span's first onset only (S4.3 "The span start"). The fixed families take their own window step (S4.3 "Fixed
layers"); their notes enter L's chain as one-candidate layers, a fixed layer's `pick` being its MIDI note (nothing
ranks it).

The span seam (S4.2): a span start reads the previous span's PLANNED notes in natural pitches, and only an ADJACENT
spun span's: a pedal span's close reads EMPTY, and so does one across a gap between spans (S4.1).

The phrase breath (stage BR.1, the BR design's S5): each window carries the breath of the door's RUNNER window at the
same (bar, w) (`SpunWindow.breath`, fill 1's `BreathTouch`), which every family reads as the span's own, CALLING,
family (`planner.phrase_breath_line` for the adapters, the fixed families in their own window steps); after G walks a
window, the breath's fixed points are held for L (`BreathAdapter.held`). At a span seam the landing span's first
window reads the previous span's planned notes through its seeds, so the breath's veto sees the approach span's last
planned note.
"""
from collections.abc import Mapping
from dataclasses import dataclass, replace
from fractions import Fraction
from typing import Any

from common.constants import PARALLEL_SEAM_TAIL_NOTES
from common.constants_figuration import (
    DIATONIC_DEGREE_COUNT,
    FIGURE_FAMILY_DIALOGUE,
    FIGURE_FAMILY_LEAPBASS,
    FIGURE_FAMILY_PARALLEL,
    SPUN_FIGURE_FAMILIES,
)
from common.constants_texture import SEAT_CLASS_PRINCIPAL
from common.domain import FigurationSpec, FormalPlan, HarmonicGrid, Note, Scoring
from common.domain_line_plan import LinePlanDoor, RawNote
from common.domain_span_texture import SpanTexture
from emission.emit import spell_and_emit
from planner.line_kernel import Layer, fixed_layer, greedy_line
from planner.phrase_breath_line import BreathAdapter
from planner.spun_line_families import FixedStep, SpunAdapter, window_place
from realizer.seam_carry import SeamCarry, empty_carry, span_close
from realizer.spun_dialogue import peer_window
from realizer.spun_request import SpunWindow
from realizer.spun_window import SpanFrame, second_window, span_frame, window_support_seat
from register.chord_window import bar_windows
from register.span_frame import texture_of


@dataclass(frozen=True)
class SpanLine:
    """One span's planned principal: its part, family and role, the span's planned texture (its runner and the side
    between them), whether G is its whole line (`fixed`: the suspension, the shadow), its notes per (bar, w), and its
    layers in time order (L's chain)."""
    part: int
    family: str
    role: str
    texture: SpanTexture
    fixed: bool
    notes: Mapping[tuple[int, int], tuple[RawNote, ...]]
    bounds: Mapping[tuple[int, int], tuple[Fraction, Fraction]]
    layers: tuple[Layer, ...]


@dataclass(frozen=True, eq=False)
class _Resumed:
    """A family's adapter resumed at one window of a span: `start` takes the ranker state G left at the window
    before (None at the span's first), so a one-window `greedy_line` threads the span window to window."""
    base: SpunAdapter
    prior: Any

    def __getattr__(self, name: str) -> Any:
        return getattr(self.base, name)

    def start(self, *, window: SpunWindow, state: Any) -> Any:
        assert state is None, "a resumed adapter walks one window, so greedy_line starts it once, unthreaded"
        return self.base.start(window=window, state=self.prior)


# Every planned note so far, per part and (bar, w): the runner's (fill 1) and G's principal (fill 2) as it goes.
Sounded = Mapping[int, Mapping[tuple[int, int], tuple[RawNote, ...]]]


def sounded_runners(door: LinePlanDoor) -> dict[int, dict[tuple[int, int], tuple[RawNote, ...]]]:
    """The runner windows' notes of fill 1's *door*, the start of the running `Sounded` map."""
    return {part: {key: window.notes for key, window in windows.items()} for part, windows in door.items()}


def _raw(*, sounded: Sounded, part: int, bars: range) -> list[RawNote]:
    return [n for (bar, _w), notes in sorted(sounded.get(part, {}).items()) if bar in bars for n in notes]


def span_raw(*, spec: FigurationSpec, sounded: Sounded) -> dict[int, list[RawNote]]:
    """*spec*'s planned notes per part over its bars, keyed as the render keys them
    (`realizer.spun_gesture.render_spun_span`)."""
    seats = texture_of(spec=spec)
    bars = range(spec.start_bar, spec.start_bar + spec.bars)
    return {part: _raw(sounded=sounded, part=part, bars=bars) for part in dict.fromkeys(
        (seats.runner, seats.principal, *(s.part for s in seats.seats)))}


def span_spelled(*, spec: FigurationSpec, sounded: Sounded, grid: HarmonicGrid) -> list[Note]:
    """*spec*'s planned surface as it SOUNDS: every part's planned notes over the span's bars, spelled jointly by the
    render's own speller (`spell_and_emit`, exactly as `realizer.spun_gesture.render_spun_span` spells the span):
    the surface L judges and its post-solve assert re-reads (A.0 R33)."""
    return spell_and_emit(span_raw(spec=spec, sounded=sounded), grid)


def span_seeds(*, before: FigurationSpec | None, spec: FigurationSpec, sounded: Sounded,
               plan: FormalPlan) -> SeamCarry:
    """The close *spec*'s first window reads: the previous figuration span's, where it is spun and adjacent -- its
    planned notes per part (G's own principal among them) in natural pitches (S4.2 change 2)."""
    if before is None or before.figure_family not in SPUN_FIGURE_FAMILIES or (
            before.start_bar + before.bars != spec.start_bar):
        return empty_carry(voice_count=plan.voice_count)
    notes: list[Note] = [Note(pitch=m, onset=o, duration=d, voice=part, degree=g)
                         for part, line in span_raw(spec=before, sounded=sounded).items() for o, d, m, g in line]
    return span_close(notes=notes, spec=before, voice_count=plan.voice_count)


def _tail(*, raw: list[RawNote], voice: int) -> tuple[Note, ...]:
    """One part's closing tail for the next window's veto, in natural pitches: its last `PARALLEL_SEAM_TAIL_NOTES`
    planned notes in attack order (the seam carry's own tail, `realizer.seam_carry.span_close`)."""
    notes = [Note(pitch=m, onset=o, duration=d, voice=voice, degree=g) for o, d, m, g in raw]
    return tuple(sorted(notes, key=lambda n: n.onset))[-PARALLEL_SEAM_TAIL_NOTES:]


def bind_window(*, window: SpunWindow, spec: FigurationSpec) -> SpunWindow:
    """The moving peer's planned rhythm on a dialogue window (`spun_dialogue.peer_window`), as the dialogue binds
    it today; the leaping bass's DRAWN bar on a leaping-bass window whose span carries one (stage M1w, C3 S6.4:
    `planner.leapbass_rhythm` would stamp it at plan time -- BUILT, NOT ENABLED: nothing stamps it since Bob refused
    the drawn bass, so this branch is never taken in a compose); every other window keeps `peer` and `bass` None."""
    if spec.figure_family == FIGURE_FAMILY_LEAPBASS and spec.leapbass_grammar is not None:
        return replace(window, bass=spec.leapbass_grammar.bar_unit(window.key[0]))
    if spec.figure_family != FIGURE_FAMILY_DIALOGUE:
        return window
    assert spec.peer_grammar is not None, (
        f"the spun_dialogue span at bar {spec.start_bar} carries no peer grammar: the planner draws and stamps it "
        f"(peer_rhythm_source.stamp_peer_grammar) before fill 2 plans the peer")
    targets: tuple[int, ...] = spec.gait_variant.register_targets if spec.gait_variant is not None else ()
    return replace(window, peer=peer_window(grammar=spec.peer_grammar, targets=targets, bar=window.key[0],
                                            ends_bar=window.bounds[1] == window.bar_span[1]))


def _step(*, walk: BreathAdapter | FixedStep, window: SpunWindow, prior: Any, plan: FormalPlan
          ) -> tuple[list[RawNote], tuple[Layer, ...], Any]:
    """One window of G -- an adapter's one-window `greedy_line` resumed at *prior*, the window's phrase-breath fixed
    points held for L (`BreathAdapter.held`), or a fixed family's window step -- as its notes, its layers and the
    state the next window resumes from."""
    if isinstance(walk, BreathAdapter):
        layers: tuple[Layer, ...] = walk.held(
            layers=greedy_line(adapter=_Resumed(base=walk, prior=prior), windows=[window]))
        notes = [(lay.place.onset, lay.place.end - lay.place.onset, lay.midi, lay.pick % DIATONIC_DEGREE_COUNT + 1)
                 for lay in layers]
        return notes, layers, walk.advance(state=layers[-1].state, onset=layers[-1].onset, pos=layers[-1].pick)
    fixed, last = walk(window, prior)
    return fixed, tuple(fixed_layer(place=window_place(window=window, grid=plan.harmonic_grid, onset=o, end=o + d),
                                    pick=m, midi=m) for o, d, m, _g in fixed), last


def span_line(*, spec: FigurationSpec, scoring: Scoring, plan: FormalPlan, metre: tuple[int, int],
              sounded: Sounded, seeds: SeamCarry, walk: BreathAdapter | FixedStep) -> SpanLine:
    """G over *spec*'s windows, the second voice threaded window to window, each window carrying the phrase breath
    of fill 1's runner window at its key (module docstring)."""
    texture = texture_of(spec=spec)
    door: LinePlanDoor = spec.gait_variant.line_plan
    runner, part = texture.runner, texture.principal
    frame: SpanFrame = span_frame(spec=spec, scoring=scoring, metre=metre,
                                  opens_on_root=spec.figure_family == FIGURE_FAMILY_PARALLEL)
    tails = (seeds.tail(voice=runner), seeds.tail(voice=part))
    prior: Any = None
    notes: dict[tuple[int, int], tuple[RawNote, ...]] = {}
    bounds: dict[tuple[int, int], tuple[Fraction, Fraction]] = {}
    layers: list[Layer] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        for w, chord in enumerate(bar_windows(bar=bar, bar_length=plan.bar_length, grid=plan.harmonic_grid)):
            figure: list[RawNote] = list(sounded[runner][(bar, w)])
            base: int = window_support_seat(frame=frame, bar=bar, slot=chord.slot, w=w)
            window: SpunWindow = bind_window(spec=spec, window=second_window(
                frame=frame, bar=bar, bar_length=plan.bar_length, w=w, window=chord, runner_notes=figure,
                base_pos=base, tails=tails, breath=door[runner][(bar, w)].breath))
            here, more, prior = _step(walk=walk, window=window, prior=prior, plan=plan)
            notes[(bar, w)], bounds[(bar, w)] = tuple(here), window.bounds
            opens: bool = not layers
            layers.extend(replace(lay, adapter=walk, resets=opens and i == 0) if isinstance(walk, BreathAdapter)
                          else lay for i, lay in enumerate(more))
            tails = (_tail(raw=figure, voice=runner), _tail(raw=here, voice=part))
    return SpanLine(part=part, family=spec.figure_family, role=next(
        s.role for s in texture.seats if s.klass == SEAT_CLASS_PRINCIPAL), texture=texture,
        fixed=not isinstance(walk, BreathAdapter), notes=notes, bounds=bounds, layers=tuple(layers))
