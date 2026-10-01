"""Fill 2's L over the chain (docs/Tier3_Design/figure_memory.md S4.1 "The chain", S4.3): G's spans cut into
SEGMENTS, and one exact solve per segment (`line_kernel_solve.plan_line`, priced) against the fixed runner.

The chain is the piece's spun second-voice onsets in time order, whichever part holds the principal. It breaks at a
pedal span (its close reads EMPTY), at a T span (the principal sounds nothing there), at a gap between spans (a
declared difference from today, 0 on Q1), and at the close, which never reaches the span list. Each unbroken run is
a segment. The fixed context in view is the segment's planned runner notes, by part, so across a carrier swap each
part meets itself (S4.3 "History is keyed by PART"). A suspension or shadow span is a run of fixed layers; before a
shadow span WITHOUT a carrier swap, L keeps G's last note of the shadow's part, because the shadow's octave joins it
(S4.3 "Fixed layers"); after a swap the joint reads the part's own last runner note, and nothing is held.

L judges the SOUNDING surface (A.0 R33). Each span's G surface -- its runner and G's principal -- is spelled as the
render spells the span (`spun_line_span.span_spelled`), and L reads every fixed note, and every note where it keeps G,
at that pitch. A departure is spelling-neutral (A.0 R33b): the kernel's pruning admits it only on the speller facts
`spun_line_spelling` reads off each span's G surface, so it sounds natural and re-spells no other note. The post-solve
assert (`assert_sounding`) re-spells each span with L's line and refuses (L030), never repairs, a surface that
disagrees.

L's result is written back as notes, DEPARTURES (onset, G's sounding MIDI, L's MIDI, and the members the departure's
run cures) and RESIDUALS (each member L keeps, with the protection that blocks every cure): the kernel's provenance
(`line_kernel_cures`). Each is charged to the window of its layer; a residual's layer is its member's latest PLANNED
line note, so none lands on a fixed span's `greedy` window (S3.5).
"""
from collections.abc import Mapping, Sequence
from dataclasses import replace
from fractions import Fraction

from common.constants_figuration import DIATONIC_DEGREE_COUNT, FIGURE_FAMILY_PARALLEL
from common.domain import FigurationSpec, HarmonicGrid, Note
from common.domain_line_plan import Departure, RawNote, Residual
from planner.line_kernel import Layer
from planner.line_kernel_solve import LineSolve, plan_line
from planner.line_kernel_types import Spelling
from planner.spun_line_span import Sounded, SpanLine, span_spelled
from planner.spun_line_spelling import span_spelling
from register.span_frame import texture_of

# One span of a segment: its spec and G's line over it.
Run = list[tuple[FigurationSpec, SpanLine]]
# One span's principal notes per (bar, w): G's (`SpanLine.notes`) or L's.
Picked = Mapping[tuple[int, int], Sequence[RawNote]]
# One span's L: its notes per (bar, w), and the departures and the residuals charged to each window.
Planned = tuple[dict[tuple[int, int], tuple[RawNote, ...]], dict[tuple[int, int], tuple[Departure, ...]],
                dict[tuple[int, int], tuple[Residual, ...]]]
# Each planned note's sounding pitch, by (part, onset): a part sounds one note per onset.
Heard = dict[tuple[int, Fraction], int]


def segments(*, figurations: Sequence[FigurationSpec], lines: Mapping[int, SpanLine]) -> list[Run]:
    """G's spans (*lines*, by start bar) in unbroken runs: a span joins the run of the figuration right before it
    only where that figuration is the run's last span and they are adjacent."""
    runs: list[Run] = []
    before: FigurationSpec | None = None
    for spec in sorted(figurations, key=lambda f: f.start_bar):
        line: SpanLine | None = lines.get(spec.start_bar)
        joined: bool = bool(runs) and before is runs[-1][-1][0] and before.start_bar + before.bars == spec.start_bar
        if line is not None and not joined:
            runs.append([])
        if line is not None:
            runs[-1].append((spec, line))
        before = spec
    return runs


def _chain(run: Run) -> list[Layer]:
    """The segment's layers in time order, the last planned note before a same-part shadow span held."""
    layers: list[Layer] = []
    for i, (_spec, line) in enumerate(run):
        joins: bool = i + 1 < len(run) and run[i + 1][1].family == FIGURE_FAMILY_PARALLEL and (
            run[i + 1][1].part == line.part) and not line.fixed
        layers.extend(line.layers[:-1] + ((replace(line.layers[-1], held=True),) if joins else line.layers[-1:]))
    return layers


def _view(sounded: Sounded, part: int, notes: Picked) -> Sounded:
    """*sounded* with *part*'s notes over one span replaced by *notes* (G's or L's)."""
    return {**sounded, part: {**sounded.get(part, {}), **notes}}


def sounding(*, run: Run, sounded: Sounded, grid: HarmonicGrid, picked: Sequence[Picked]) -> Heard:
    """Every planned note of the segment as it SOUNDS, span by span: the span's runner notes (*sounded*) and its
    principal's *picked* notes (G's or L's), spelled jointly as the render spells the span (A.0 R33)."""
    found: Heard = {}
    for (spec, line), notes in zip(run, picked, strict=True):
        view: Sounded = _view(sounded, line.part, notes)
        found.update(((n.voice, n.onset), n.pitch) for n in span_spelled(spec=spec, sounded=view, grid=grid))
    return found


def _spelling(run: Run, sounded: Sounded, grid: HarmonicGrid) -> dict[tuple[int, Fraction], Spelling]:
    """What the speller can re-spell around each of G's notes, span by span, on G's surface (A.0 R33b)."""
    return {(line.part, onset): facts for spec, line in run for onset, facts in span_spelling(
        spec=spec, part=line.part, sounded=_view(sounded, line.part, line.notes), grid=grid).items()}


def _runners(run: Run, sounded: Sounded, g_heard: Heard) -> dict[int, list[Note]]:
    """The fixed context in view: each span's planned runner notes, by part, as they sound."""
    fixed: dict[int, list[Note]] = {}
    for spec, line in run:
        runner: int = texture_of(spec=spec).runner
        fixed.setdefault(runner, []).extend(Note(pitch=g_heard[(runner, o)], onset=o, duration=d, voice=runner,
                                                 degree=g) for key in line.notes for o, d, _m, g in sounded[runner][key])
    return fixed


def assert_sounding(*, run: Run, sounded: Sounded, grid: HarmonicGrid, planned: Sequence[Picked],
                    g_heard: Heard) -> None:
    """A.0 R33's post-solve assert: each span re-spelled with L's line (*planned*) sounds every note L keeps at its
    G-spelled pitch (*g_heard*) and every departure at its natural pitch -- refused (L030), never repaired."""
    departed: dict[tuple[int, Fraction], int] = {
        (line.part, o): m for (_spec, line), span in zip(run, planned, strict=True) for key, found in span.items()
        for (o, _d, m, _g), (_o, _gd, g_m, _gg) in zip(found, line.notes[key], strict=True) if m != g_m}
    l_heard: Heard = sounding(run=run, sounded=sounded, grid=grid, picked=planned)
    wrong = sorted((key, pitch) for key, pitch in l_heard.items() if pitch != departed.get(key, g_heard[key]))
    assert not wrong, (
        f"L's sounding assert (A.0 R33): re-spelled with L's line, the span sounds (part, onset) -> pitch {wrong[:3]} "
        f"where G's surface sounds {[g_heard[key] for key, _p in wrong[:3]]} and a departure its natural pitch "
        f"{[departed[key] for key, _p in wrong[:3] if key in departed]}: a departure re-spelled the surface L judged "
        f"-- refused, never repaired (L030)")


def plan_segment(*, run: Run, sounded: Sounded, metre: tuple[int, int], grid: HarmonicGrid) -> list[Planned]:
    """L over one segment, as each span's notes (G's wherever L keeps them), departures and residuals."""
    g_heard: Heard = sounding(run=run, sounded=sounded, grid=grid, picked=[line.notes for _spec, line in run])
    facts: dict[tuple[int, Fraction], Spelling] = _spelling(run, sounded, grid)
    layers: list[Layer] = [replace(lay, sounds=g_heard[(lay.place.part, lay.place.onset)],
                                   spelling=facts[(lay.place.part, lay.place.onset)]) for lay in _chain(run)]
    owner: list[int] = [i for i, (_spec, line) in enumerate(run) for _lay in line.layers]
    solve: LineSolve = plan_line(layers=layers, fixed=_runners(run, sounded, g_heard), metre=metre, priced=True,
                                 domain=None)
    notes = [{key: list(found) for key, found in line.notes.items()} for _spec, line in run]
    departs: list[dict[tuple[int, int], list[Departure]]] = [{} for _ in run]
    for m, cures in zip(solve.departures, solve.cures):
        lay, pick, midi = layers[m], solve.picks[m], solve.midis[m]
        here: list[RawNote] = notes[owner[m]][lay.place.window]
        at: int = next(k for k, n in enumerate(here) if n[0] == lay.place.onset)
        here[at] = (here[at][0], here[at][1], midi, pick % DIATONIC_DEGREE_COUNT + 1)
        departs[owner[m]].setdefault(lay.place.window, []).append(Departure(
            onset=lay.place.onset, reference_midi=lay.sounds, planned_midi=midi, cures=cures))
    assert_sounding(run=run, sounded=sounded, grid=grid, planned=notes, g_heard=g_heard)
    kept: list[dict[tuple[int, int], list[Residual]]] = [{} for _ in run]
    for m, residual in solve.residuals:
        assert not run[owner[m]][1].fixed, (
            f"L's residual at {residual.member.onset} is charged to the fixed span at bar "
            f"{run[owner[m]][0].start_bar}: the kernel charges a residual to its latest PLANNED line note "
            f"(line_kernel_cures)")
        kept[owner[m]].setdefault(layers[m].place.window, []).append(residual)
    return [({key: tuple(found) for key, found in span.items()}, {key: tuple(d) for key, d in gone.items()},
             {key: tuple(r) for key, r in left.items()}) for span, gone, left in zip(notes, departs, kept)]
