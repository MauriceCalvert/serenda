"""nvoice_s1_5a_render -- S1.5a's dark reporter, the RENDER layer: one plan composed twice in process, A as production
composes it (the companion thread off) and B through the threaded model (the thread on, what S1.5a's commit B wires),
each re-rendered through the shared body loop for its per-span decisions (prelude_voices.md sec 10 S1.5a; the S1.5a
build plan, "Commit R").

`render` is `driver.compose` itself, in process: no output folder (nothing is written) and no performance render,
but WITH the trace, whose text (`PipelineTracer.get_output`, what a composed `.trace` holds) is kept, so the stage's
`.trace` delta is measured, not reconstructed. B's model is production's own with `thread_companions` set
(`threaded`), the one knob R adds, through the model injection point `driver.compose` sanctions. A render the engine
refuses (an AssertionError raised in src/, L030) is RECORDED with its raising line (`nvoice_plan_read.raised_at`);
any other exception propagates. The composed plan's body is then rendered AGAIN through `render_spans`, with the
model's own gate and a recording tracer that keeps each span's notes; the loop's tally gives each span start's
companion seed. That direct render must BE the composed body (`assert_body`): the composed notes in the figuration
spans' bars, as an exact multiset, and every other composed note in a cadence's bars -- or its per-span columns
would describe a body the compose did not play. It is ASSERTED, R-data's stop 3 as the instrument's own defect: a
mismatch aborts the run before anything is staged, since the rows it would stage are not the composed piece's; the
fix is this layer, and R-data re-runs.

A LEAN (`leans`) is read off a suspension span's principal: a note struck at a chord window's start that another of
its notes follows before the window's next strike -- the prepared suspension's shape (`spun_suspension._suspension`
re-strikes the carried pitch and resolves it a step down at the strike's midpoint), which the plain held support
never makes (it holds each strike to the next). Its PREPARATION (`prep`, the plan's D5) is the voice's previous
sounding note: consonant against the figure note sounding at the preparation's onset (the engine's own reading of
it, `_fig_sounding`: the last figure note attacking no later, which the lean's own dissonance test reads too; and
the families' own `_consonance_rank`), a chord tone of its own slot, and the same spelled pitch the lean
re-strikes; beside it, how many runner notes in the lean's slot one piece spells otherwise than the other
(`spell_lines`' cross-voice suppression). PRIVATE CROSS-MODULE READS (engine judgements no tool may restate):
`spun_vertical._consonance_rank`, `spun_vertical._fig_sounding` and `spun_suspension._DISSONANT`.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from typing import Mapping, Sequence

from checker.piece_checker_faults import PieceFault
from common.constants import FIGURE_FAMILY_SUSPENSION
from common.domain import FigurationSpec, FormalPlan, Note, Scoring
from common.domain_model_parts import PITCH_CLASSES
from composition_model.base import CompositionModel
from composition_model.device_schedule_vm_route import resolved_plan
from driver import compose
from driver_pipeline import output_stem
from nvoice_cells import changed
from nvoice_plan_read import raised_at
from realizer.span_render_loop import SpanTally, render_spans
from realizer.spun_suspension import _DISSONANT
from realizer.spun_vertical import _consonance_rank, _fig_sounding
from register.chord_window import bar_windows
from theory.grid_harmony import slot_at
from theory.metre import strong_beat_onsets_in_range
from tracer import NullTracer, get_tracer

LeanKey = tuple[Fraction, int]   # (onset, voice)


@dataclass(frozen=True)
class Piece:
    """One composed piece reduced to what the reporter reads; empty but for `refusal` when the engine refused it."""
    notes: tuple[Note, ...]
    faults: tuple[PieceFault, ...]
    trace: str                                  # the composed piece's .trace text
    plan: FormalPlan | None
    scoring: Scoring | None
    metre: tuple[int, int] | None
    stem: str | None                            # the output stem its files are named by (`output_stem`)
    tally: Mapping[int, SpanTally]              # span start -> the loop's tally (its companion seed)
    spans: Mapping[int, tuple[Note, ...]]       # span start -> the notes it rendered
    refusal: Mapping[str, str] | None           # type, message_first_line, raised_at


class _Spans(NullTracer):
    """A `NullTracer` that keeps the notes each span rendered, by its start bar."""

    def __init__(self) -> None:
        self.spans: dict[int, tuple[Note, ...]] = {}

    def trace_render_span(self, spec: FigurationSpec, notes: list[Note], plan: FormalPlan) -> None:
        self.spans[spec.start_bar] = tuple(notes)


def threaded(*, model: CompositionModel) -> CompositionModel:
    """*model*'s class with the companion thread ON (`thread_companions`, R's one production knob, deleted at B)."""
    return type(f"Threaded{type(model).__name__}", (type(model),), {"thread_companions": True})()


def render(*, request: Mapping[str, object], model: CompositionModel) -> Piece:
    """Compose one piece in process through *model*, writing nothing; an engine refusal is recorded, not raised."""
    try:  # lawcheck: L001 a render refusal (L030) on one plan is a measured outcome of the reporter (R-data stop 2), recorded with its raising line; every other exception type propagates
        result = compose(brief_dict=dict(request), output_dir=None, trace=True, humanise_profile=None, model=model)
    except AssertionError as exc:
        return Piece(notes=(), faults=(), trace="", plan=None, scoring=None, metre=None, stem=None, tally={}, spans={},
                     refusal={"type": type(exc).__name__, "message_first_line": (str(exc).splitlines() or [""])[0],
                              "raised_at": raised_at(exc=exc)})
    plan, brief, trace = result.plan, result.brief, get_tracer().get_output()
    assert brief is not None and result.scoring is not None, "compose returns the brief and scoring it used"
    recorder = _Spans()
    body, tally = render_spans(plan=plan, resolved=resolved_plan(brief=brief, plan=plan), scoring=result.scoring,
                               bar_length=plan.bar_length, metre=brief.metre, tracer=recorder,
                               thread_companions=model.thread_companions)
    assert_body(notes=result.notes, body=body, plan=plan)
    return Piece(notes=tuple(result.notes), faults=tuple(result.faults), trace=trace, plan=plan,
                 scoring=result.scoring, metre=brief.metre, stem=output_stem(brief=brief), tally=tally,
                 spans=recorder.spans, refusal=None)


def assert_body(*, notes: Sequence[Note], body: Sequence[Note], plan: FormalPlan) -> None:
    """The loop's direct render IS the composed body: the composed notes in the figuration spans' bars, as an exact
    multiset, and every other composed note in a cadence's bars."""
    spans = {bar for fg in plan.figurations for bar in range(fg.start_bar, fg.start_bar + fg.bars)}
    closes = {bar for c in plan.cadences for bar in range(c.bar - c.bars + 1, c.bar + 1)}
    composed, rendered = Counter(n for n in notes if int(n.onset // plan.bar_length) + 1 in spans), Counter(body)
    assert composed == rendered, (
        f"S1.5a render: the loop's direct render differs from the composed body -- {sum((composed - rendered).values())} "
        f"composed notes it lacks, {sum((rendered - composed).values())} it adds -- so its per-span columns would "
        f"describe a body the compose did not play: the loop's inputs are not the model's (fix this layer)")
    stray = sorted({int(n.onset // plan.bar_length) + 1 for n in notes} - spans - closes)
    assert not stray, f"S1.5a render: composed notes in bars {stray}, which no figuration span or cadence covers"


def leans(*, piece: Piece) -> dict[LeanKey, tuple[Note, int]]:
    """Every lean of *piece*, keyed (onset, voice), with the runner of its span (module docstring)."""
    assert piece.plan is not None and piece.metre is not None, "a refused piece has no leans to read"
    out: dict[LeanKey, tuple[Note, int]] = {}
    for fg in (f for f in piece.plan.figurations if f.figure_family == FIGURE_FAMILY_SUSPENSION):
        assert fg.texture is not None, f"S1.5a render: the span at bar {fg.start_bar} carries no planned texture"
        line = [n for n in piece.spans[fg.start_bar] if n.voice == fg.texture.principal]
        for w in (w for bar in range(fg.start_bar, fg.start_bar + fg.bars)
                  for w in bar_windows(bar=bar, bar_length=piece.plan.bar_length, grid=piece.plan.harmonic_grid)):
            # the window's next strike, as the engine's `window_strikes` reads it (its end where none is left)
            strike_end = min((s for s in strong_beat_onsets_in_range(start=w.win_start, end=w.win_end,
                                                                     metre=piece.metre) if s > w.win_start),
                             default=w.win_end)
            struck = [n for n in line if n.onset == w.win_start]
            if struck and any(w.win_start < n.onset < strike_end for n in line):
                out[(w.win_start, fg.texture.principal)] = (struck[0], fg.texture.runner)
    return out


def prep(*, piece: Piece, other: Piece, lean: Note, runner: int) -> dict[str, object]:
    """The lean's preparation in *piece* (module docstring), and its slot's runner notes *piece* spells otherwise
    than *other*."""
    assert piece.plan is not None, "a refused piece has no preparation to read"
    prepared = max((n for n in piece.notes if n.voice == lean.voice and n.onset < lean.onset), key=lambda n: n.onset)
    figure = _fig_sounding(onset=prepared.onset, fig_notes=[(n.onset, n.duration, n.pitch, n.degree) for n in sorted(
        (n for n in piece.notes if n.voice == runner), key=lambda n: n.onset)])
    slot = slot_at(grid=piece.plan.harmonic_grid, onset=lean.onset)
    mine, theirs = (Counter((n.onset, n.pitch, n.duration) for n in p.notes
                            if n.voice == runner and slot.start <= n.onset < slot.end) for p in (piece, other))
    return {"prep_consonant": _consonance_rank(figure - prepared.pitch) != _DISSONANT,
            "prep_chord_tone": prepared.pitch % PITCH_CLASSES in slot_at(  # lawcheck: L028 midi -> pitch class
                grid=piece.plan.harmonic_grid, onset=prepared.onset).chord_pcs,
            "prep_same_pitch": prepared.pitch == lean.pitch, "runner_respelled": changed(before=theirs, after=mine)}
