"""What the passage engine's SURFACE tests share, for every genre on the engine (`docs/Tier3_Design/violin_prelude.md`
S11.10 step 5; the harness, `tests/solo_line_frame_fixtures.py` and `cello_prelude_passage.md` S7.10): the rules, the
exact SURFACE CENSUS, a line on a fixed walk, and a line through the engine's own hooks, the Form's render and the
real checker. Each takes the `PassageGenre` it runs for: its slice, walk grammar, grain and instrument.

THE SURFACE CENSUS is an exact dynamic programme over walk state x rank state x M1 colour: every walk the placed
plan admits (the walk chain's own `step` from `start_state` through the live states of `backward`), and at every
bar every colour the walk licenses -- plain, or the applied dominant the bar may become
(`solo_line_quality.applied_chord`, the one definition the draw reads, and a share above nothing) -- each bar
written by the surface's own `bar_surface` under the chord it SOUNDS: its realised triad
(`solo_line_frame_walk.realised_triad`), or the applied dominant on its root, which is the major triad whose root
falls a fifth to the next bar's. States that write the same bar the same way merge, so every realisation is
counted and every distinct bar is written once. On every realisation it asserts what S11.10 item 5 asks: every
re-fit finds its ranks (a refit asserts otherwise), no three bars identical, no pitch three times running, D the
lowest note on the summit's slot 1 and T on the cadence's, the apex the unique maximum, the range inside the
compass. A TWIN plan -- the same draw placed a fifth lower on the instrument shifted a fifth down -- is written in
lock-step, every bar asserted to be the original's a fifth lower (the swap test through the surface).

THE COPY LAWS (C3, `cello_prelude_passage.md` S12), asserted on every realisation of a genre whose expectation file
declares them (`census_laws`; the cello declares all three, the violin none): `fresh_entry` -- a fall passage's
first bar off the home dominant sounds no STRANDS (a voicing's three upper ranks) an earlier fall bar sounded, over
any bass; `close` -- from the cadence bar to the return, no fall bar re-sounds an earlier fall bar, exactly or over
another bass (V1.1b's C1 in its strand form); `pedal_holds` -- no guarded bar is entered by a hold its pedal's
rule refuses, read from the genre's COMMITTED rules (`walk_guards`), so a plan walked under another rule is judged
by the committed one. The census carries the strands the realisation has sounded beside the rank state when a strand
law is declared. `census_under` runs the census under given rules and laws, which the laws' must-rejects need
(the tip's records, the cello on `once`); `copy_laws` is one fall bar's check, which the carry-order fixture
drives directly.

A census bar is written from the surface's own written pitches: sounding for every chord bar; in minor the
summit's run is written on the natural scale and the speller raises its 6th and 7th -- a bar no identity,
repeat-run, range or apex law can tell apart from its spelling.

NOT collected (no `_test` suffix).
"""
from __future__ import annotations

import functools
import random
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

from common.constants import PITCH_CLASS_NAMES, SEED_CONTENT_VARIANT_SALT
from common.domain import (DramaturgicArc, FormalPlan, FrameDraw, FramePlan, Note, ResolvedBrief)
from common.domain_frame_rules import FrameRules
from composition_model.base import PlanSpans
from composition_model.solo_line import SoloLineModel
from composition_model.solo_line_frame_keys import walk_guards
from composition_model.solo_line_frame_rules import load_frame_rules
from composition_model.solo_line_frame_view import section_spans
from composition_model.solo_line_frame_walk import realised_triad
from composition_model.solo_line_passage import START, BarPart, bar_parts, bar_surface, passage_line, surface
from composition_model.solo_line_quality import applied_chord, load_applied
from composition_model.solo_line_walk import State, start_state, step
from composition_model.solo_line_walk_anchors import CLOSE_ARCH, NUMERALS, natural_scale
from composition_model.solo_line_walk_grid import SOLO_VOICE, walk_grid
from composition_model.solo_line_walk_rules import BarRule
from driver_scoring import Scoring
from common.testing.scoring_builders import a_lines_scoring
from planner.key_journey_resolver import resolve_journey
from tests.solo_line_frame_fixtures import (CENSUS_LAWS, ENGINE, PassageGenre, forward, grammar, key_at, plan_rules,
                                            walks)
from theory.grid_harmony import dominant_triad_pcs, slot_at
from theory.metre import bar_length
from tracer import NullTracer

FORM = SoloLineModel()
_FALLING_FIFTH = 5            # semitones up to the root a bar's root falls a fifth onto
_PITCH_CLASSES = 12
_RUN = 3                      # a pitch this many times running, or this many identical bars, is refused
_SUMMIT = "summit"
_FALL = "fall"
FRESH, CLOSE, HOLDS = CENSUS_LAWS          # the copy laws a genre may declare (`census_laws`, C3); HOLDS is the
                                           # law `pedal_holds`, never `solo_line_frame_keys.PEDAL_HOLDS`, its rules


def rules(genre: PassageGenre) -> FrameRules:
    return load_frame_rules(slice_name=genre.slice)


@functools.lru_cache(maxsize=None)
def scoring_of(genre: PassageGenre) -> Scoring:
    """The genre's one voice scored on its instrument, as a compose scores it."""
    return a_lines_scoring(stems=(genre.instrument,))


def sounded(*, key: str, root: int, applied: bool) -> frozenset[int]:
    """The chord a bar sounds: its realised triad, or the applied dominant on its root."""
    if applied:
        return dominant_triad_pcs(PITCH_CLASS_NAMES[(root + _FALLING_FIFTH) % _PITCH_CLASSES])
    return realised_triad(key=key, root=root)


@dataclass(frozen=True)
class SurfaceCensus:
    walks: int
    realisations: int
    bars_written: int


def surface_census(genre: PassageGenre, *, plan: FramePlan, twin: FramePlan | None) -> SurfaceCensus:
    """The exact surface census of `plan`, asserting S11.10 item 5's laws and the genre's declared copy laws on
    every realisation, and `twin`'s surface a fifth lower on every one (when given)."""
    return census_under(genre, plan=plan, twin=twin, frame=rules(genre), laws=genre.expected.census_laws)


def census_under(genre: PassageGenre, *, plan: FramePlan, twin: FramePlan | None, frame: FrameRules,
                 laws: tuple[str, ...]) -> SurfaceCensus:
    """`surface_census` with the surface written under `frame` and the copy laws `laws` asserted."""
    walk_rules, beta = plan_rules(genre, plan)
    parts = bar_parts(plan=plan, rules=frame)
    keys = [key_at(plan, bar) for bar in range(1, plan.walk.bars + 1)]
    shares = load_applied(slice_name=genre.walk_grammar)
    cadence = next(a.first_bar for a in plan.walk.arch if a.name == CLOSE_ARCH)
    write = _writer(genre, plan=plan, twin=twin, parts=parts, keys=keys, cadence=cadence, frame=frame)
    strands = bool({FRESH, CLOSE} & set(laws))
    refused = committed_refusals(genre, plan=plan) if HOLDS in laws else {}
    start = start_state(rules=walk_rules)
    front: dict[tuple, int] = {}
    for colour in _colours(plan=plan, bar=1):
        notes, rank = write(0, start[0], colour, START)
        heard = _heard(laws=laws, plan=plan, part=parts[0], rank=rank, heard=frozenset(), cadence=cadence)
        front[(start, colour, rank, notes, 1, heard if strands else None)] = 1
    written = len(front)
    for k in range(len(walk_rules) - 1):
        reached: dict[tuple, int] = {}
        for (state, colour, rank, notes, same, heard), count in front.items():
            for root in walk_rules[k + 1].roots:
                stepped = step(rule=walk_rules[k], following=walk_rules[k + 1], grammar=grammar(genre), state=state,
                               root=root)
                if stepped is None or stepped[1] not in beta[k + 1]:
                    continue
                if colour and not _licensed(plan=plan, rules=walk_rules, shares=shares, k=k, here=state[0], there=root):
                    continue
                assert not (root == state[0] and root in refused.get(k + 2, frozenset())), (
                    f"census law pedal_holds: bar {k + 2} is entered by a hold on {root}, which its pedal's rule "
                    f"refuses")
                for colour2 in _colours(plan=plan, bar=k + 2):
                    notes2, rank2 = write(k + 1, root, colour2, rank)
                    same2 = same + 1 if notes2 == notes else 1
                    assert same2 < _RUN, f"bar {k + 2}: {_RUN} identical bars {notes2}"
                    seq = notes[-(_RUN - 1):] + notes2
                    assert all(len(set(seq[i:i + _RUN])) > 1 for i in range(len(seq) - _RUN + 1)), (
                        f"bar {k + 2}: a pitch {_RUN} times running in {seq}")
                    heard2 = _heard(laws=laws, plan=plan, part=parts[k + 1], rank=rank2, heard=heard or frozenset(),
                                    cadence=cadence)
                    key = (stepped[1], colour2, rank2, notes2, same2, heard2 if strands else None)
                    reached[key] = reached.get(key, 0) + count
        front = reached
        written += len(front)
    return SurfaceCensus(walks=walks(forward(genre, walk_rules, beta)), realisations=sum(front.values()),
                         bars_written=written)


def committed_refusals(genre: PassageGenre, *, plan: FramePlan) -> dict[int, frozenset[int]]:
    """The roots each guarded bar of `plan` refuses a hold on under the genre's COMMITTED `pedal_holds`."""
    frame = rules(genre)
    return walk_guards(spans=section_spans(draw=plan.draw, rules=frame), passages=plan.passages,
                       pedal_holds=frame.pedal_holds)[1]


def _heard(*, laws: tuple[str, ...], plan: FramePlan, part: BarPart, rank: tuple, heard: frozenset,
           cadence: int) -> frozenset:
    """The strands sounded after this bar, the copy laws held on it where it is a fall bar."""
    if part.passage is None or part.passage.figure != _FALL:
        return heard
    return copy_laws(laws=laws, plan=plan, part=part, voicing=rank[0], heard=heard, cadence=cadence)


def copy_laws(*, laws: tuple[str, ...], plan: FramePlan, part: BarPart, voicing: tuple[int, ...],
              heard: frozenset, cadence: int) -> frozenset:
    """C3's strand laws at one fall bar, given the strands the piece's earlier fall bars sounded, and the strands
    sounded after it: `fresh_entry` (a passage's first bar off the home dominant) and `close` (every fall bar from
    the cadence bar on) sound no strands an earlier fall bar sounded, over any bass."""
    strands = voicing[1:]
    first = part.bar == part.passage.first_bar and part.passage.bass != plan.dominant
    assert not (FRESH in laws and first and strands in heard), (
        f"census law fresh_entry: bar {part.bar}, the first bar of {part.passage.role}, sounds strands {strands} an "
        f"earlier fall bar sounded")
    assert not (CLOSE in laws and part.bar >= cadence and strands in heard), (
        f"census law close: bar {part.bar} ({part.passage.role}) re-sounds the strands {strands} of an earlier fall "
        f"bar after the cadence")
    return heard | {strands}


def _colours(*, plan: FramePlan, bar: int) -> tuple[bool, ...]:
    """Plain, and applied where the frame lets the bar carry one (the next bar decides whether it can)."""
    return (False,) if bar in plan.walk.plain or bar == plan.walk.bars else (False, True)


def _licensed(*, plan: FramePlan, rules: tuple[BarRule, ...], shares: dict, k: int, here: int, there: int) -> bool:
    """Whether bar k+1 (0-based k) may be an applied dominant when the next bar's root is `there`."""
    leaving, arriving = rules[k].key, rules[k + 1].key
    degree = natural_scale(leaving).index(here) + 1
    chord = applied_chord(home_key=plan.home_key, leaving=(leaving, degree),
                          arriving=(arriving, natural_scale(arriving).index(there) + 1))
    return chord is not None and shares[leaving[1]].get(NUMERALS[degree - 1], 0.0) > 0


def _writer(genre: PassageGenre, *, plan: FramePlan, twin: FramePlan | None, parts: tuple[BarPart, ...],
            keys: list[str], cadence: int, frame: FrameRules) -> Callable:
    """Write bar k (0-based) under `root` and its colour after `rank`, holding it to the laws (and the twin)."""
    twin_parts = None if twin is None else bar_parts(plan=twin, rules=frame)
    twin_keys = None if twin is None else [key_at(twin, bar) for bar in range(1, twin.walk.bars + 1)]

    def write(k: int, root: int, colour: bool, rank: object) -> tuple[tuple[int, ...], object]:
        part = parts[k]
        notes, rank2 = bar_surface(plan=plan, rules=frame, part=part, before=rank,
                                   members=sounded(key=keys[k], root=root, applied=colour))
        _laws(plan=plan, part=part, notes=notes, cadence=cadence)
        if twin is not None:
            shift = twin.tonic - plan.tonic
            moved = _moved(rank=rank, shift=shift)
            twin_notes, twin_rank = bar_surface(
                plan=twin, rules=frame, part=twin_parts[k], before=moved,
                members=sounded(key=twin_keys[k], root=(root + shift) % _PITCH_CLASSES, applied=colour))
            assert twin_notes == tuple(p + shift for p in notes) and twin_rank == _moved(rank=rank2, shift=shift), (
                f"bar {k + 1}: the twin writes {twin_notes}, not {notes} moved {shift}")
        return notes, rank2
    return write


def _moved(*, rank: tuple, shift: int) -> tuple:
    """A rank state `shift` semitones away: its own ranks, and every strand it remembers."""
    local, heard = rank
    return _local(local=local, shift=shift), frozenset(tuple(p + shift for p in strands) for strands in heard)


def _local(*, local: object, shift: int) -> object:
    if local is None:
        return None
    return local + shift if isinstance(local, int) else tuple(p + shift for p in local)


def _laws(*, plan: FramePlan, part: BarPart, notes: tuple[int, ...], cadence: int) -> None:
    lo, hi = plan.compass
    assert lo <= min(notes) and max(notes) <= hi, f"bar {part.bar}: {notes} leaves the compass {plan.compass}"
    summit = part.gesture == _SUMMIT
    assert max(notes) <= plan.apex and notes.count(plan.apex) == (1 if summit else 0), (
        f"bar {part.bar}: the apex {plan.apex} sounds {notes.count(plan.apex)} time(s) in {notes}; once, in the summit")
    assert not summit or notes[0] == plan.dominant == min(notes), f"the summit {notes} is not over D {plan.dominant}"
    assert part.bar != cadence or notes[0] == plan.tonic == min(notes), (
        f"the cadence bar {part.bar} {notes} does not stand on T {plan.tonic}")


# ------------------------------------------------------------------------------------------ a line on a fixed walk
def first_walk(genre: PassageGenre, plan: FramePlan) -> tuple[int, ...]:
    """The walk that takes, bar by bar, the lowest live root: deterministic, no seed. Degrees of each bar's key."""
    walk_rules, beta = plan_rules(genre, plan)
    state: State = start_state(rules=walk_rules)
    roots = [state[0]]
    for k in range(len(walk_rules) - 1):
        stepped = min((s for s in (step(rule=walk_rules[k], following=walk_rules[k + 1], grammar=grammar(genre),
                                        state=state, root=root) for root in walk_rules[k + 1].roots)
                       if s is not None and s[1] in beta[k + 1]), key=lambda s: s[1][0])
        state = stepped[1]
        roots.append(state[0])
    return tuple(natural_scale(rule.key).index(root) + 1 for rule, root in zip(walk_rules, roots))


def fixed_line(genre: PassageGenre, plan: FramePlan) -> tuple[list[Note], object]:
    """`plan` on `first_walk`, plain, through the real grid, the passage line and the Form's render."""
    grid = walk_grid(plan=plan.walk, walk=first_walk(genre, plan), secondaries={},
                     key_journey=[(r.first_bar, r.key) for r in plan.walk.regions], cadences=[])[1]
    line, _states = passage_line(plan=plan, rules=rules(genre), grid=grid,
                                 open_strings=scoring_of(genre).voice_open_strings()[SOLO_VOICE])
    return _render(genre, brief=None, bars=plan.walk.bars, metre=plan.draw.metre, line=line, grid=grid), grid


# ------------------------------------------------------------------------------------------ the engine's own path
class Recorder(NullTracer):
    def __init__(self) -> None:
        self.lines: list[str] = []

    def trace_decision(self, line: str) -> None:
        self.lines.append(line)


@dataclass(frozen=True)
class EngineLine:
    brief: ResolvedBrief
    spans: PlanSpans
    notes: list[Note]
    trace: tuple[str, ...]


def engine_line(genre: PassageGenre, *, draw: FrameDraw, home_key: str, content: int) -> EngineLine:
    """The piece `draw` gives in `home_key` through the Form's five hooks (dispatched to the passage engine), its
    content stream seeded `content`, and the Form's render."""
    merged = {"plan_models": genre.slice, "line_engine": ENGINE, "walk_grammar": genre.walk_grammar}
    metre = FORM.pinned_metre(merged=merged, seed=draw.seed, mode=draw.mode)
    labels = FORM.journey_labels(merged=merged, mode_key=draw.mode, tonic="", dominant_label="", answer_interval=0,
                                 seed=draw.seed, scope="")
    brief = _brief(genre, draw=draw, home_key=home_key, metre=metre,
                   path=resolve_journey(home_key=home_key, journey=labels))
    body, tracer = FORM.body_bars(brief=brief), Recorder()
    arc = DramaturgicArc(climax_bar=1, tension_curve=[0.0] * body, register_apex={})
    journey, cadences = FORM.plan_spine(brief=brief, pair=None, body_bars=body, jitter_rng=None, arc=arc,
                                        scoring=scoring_of(genre), metre=metre, templates_path=Path(),
                                        inversion_interval=0,
                                        cadence_rng=random.Random(content), tracer=tracer)
    spans = FORM.build_spans(brief=brief, pair=None, scoring=scoring_of(genre), arc=arc, cadences=cadences,
                             key_journey=journey, total_bars=body, content_rng=random.Random(content), tracer=tracer,
                             register_frame=None)
    notes = _render(genre, brief=brief, bars=body, metre=metre, line=spans.line, grid=spans.harmonic_grid)
    return EngineLine(brief=brief, spans=spans, notes=notes, trace=tuple(tracer.lines))


def compose_stream(draw: FrameDraw) -> int:
    """The content stream a compose of `draw`'s seed would draw from (formal_planner's own salt)."""
    return draw.seed + SEED_CONTENT_VARIANT_SALT


def _brief(genre: PassageGenre, *, draw: FrameDraw, home_key: str, metre: tuple[int, int],
           path: list[str]) -> ResolvedBrief:
    return ResolvedBrief(
        genre=genre.slice, affect="", mode=draw.mode, home_key=home_key, subject_key_path=path, answer_key_path=None,
        archetype="", metre=metre, voice_count=1, thematic_voices=1, subject_length_bars=1, inversion_distances=[0], stretto="none",
        opening_degree=1, harmonic_rhythm="bar", scope="", opening_octave=0, subject_modulates=False,
        answer_interval=0, exordium="", seed=draw.seed, rhythmic_archetype="", composition_model=FORM.name,
        plan_models=genre.slice, line_engine=ENGINE, walk_grammar=genre.walk_grammar,
        base_subdivision=genre.subdivision)


def _render(genre: PassageGenre, *, brief: ResolvedBrief | None, bars: int, metre: tuple[int, int], line: tuple,
            grid: object) -> list[Note]:
    """The Form's own render of a planned line (it reads the plan's line and grid alone)."""
    plan = FormalPlan(genre=genre.slice, voice_count=1, total_bars=bars, body_bars=bars,
                      bar_length=bar_length(metre=metre),
                      entries=[], episodes=[], cadences=[], arc=DramaturgicArc(climax_bar=1, tension_curve=[0.0] * bars,
                                                                              register_apex={}),
                      harmonic_grid=grid, coverage_validated=True, line=line)
    return FORM.render_model_body(brief=brief, plan=plan, pair=None, scoring=scoring_of(genre),
                                  bar_length=bar_length(metre=metre), tracer=NullTracer())


def chords_of(*, grid: object, bars: int, metre: tuple[int, int]) -> list[frozenset[int]]:
    """Each bar's chord as the grid sounds it."""
    onset, out = Fraction(0), []
    for _bar in range(bars):
        out.append(frozenset(slot_at(grid=grid, onset=onset).chord_pcs))
        onset += bar_length(metre=metre)
    return out


def written(genre: PassageGenre, *, plan: FramePlan, grid: object) -> tuple[tuple[int, ...], ...]:
    """The surface's written pitches, bar by bar, over the grid's chords."""
    return surface(plan=plan, rules=rules(genre), chords=chords_of(grid=grid, bars=plan.walk.bars,
                                                                    metre=plan.draw.metre))[0]
