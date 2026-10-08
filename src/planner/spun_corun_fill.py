"""Fill 2's CO-RUN TURN (stage A3b.2, `output/nvoice_parts/a3b/design.md` revision 4.1): the turn's spans grouped, and
for every admissible derivation of the head the co-run SOLVED over the whole turn, then the derivation chosen ONCE
(`planner.spun_corun_plan.plan_corun_turn`).

Per candidate:
- the derivation's LITERAL build (`realizer.spun_corun.corun_window_notes`, at the register's seats and the pace's walk
  bars) gives each window's onsets and each onset's contour move (`planner.spun_line_corun.CoRunLiteral`); its pitches
  are discarded;
- the co-run family (`planner.spun_line_corun.corun_adapter`, read through the phrase breath) is solved span by span in
  TIME order by M1w's exact solve (`planner.spun_line_problem.solve`): every span opens on a barline, its first onset
  pinned to the bar's root at the seat, so each inner close reads its successor's pinned root as a known successor
  (`Known(SEAM_PINNED)`); the turn's first span is seeded, the later ones unseeded (M1w's chain rule);
- G walks each span with the solved note first (`span_line`, `bind_solved`), asserted to take every solved note;
- the surface -- the bar before and the turn, both parts as planned -- is judged by `spun_corun_tiers.judge` (the
  turn's ENTRY included: BR overnight ruling, scope of the seam veto, 2026-10-02), and the close against the following
  shadow's breath landing (`landing`, `spun_corun_successor.strikes_again`).

The co-run's first note, the pin, is known before the turn is solved (`planner.spun_corun_known`).
"""
from __future__ import annotations

from collections.abc import Mapping
from fractions import Fraction

from common.constants_figuration import DIATONIC_DEGREE_COUNT, FIGURE_FAMILY_CORUN
from common.domain import FigurationSpec, FormalPlan, GestureCell, Note, Scoring
from common.domain_corun import CORUN_FIGURE, CORUN_OUTLINE
from common.domain_line_plan import RawNote
from common.pair_relations_load import load_pair_relations
from planner.phrase_breath_line import BreathAdapter, breathing
from planner.register_corun_turns import corun_reach_of
from planner.spun_corun_plan import CoRunBuild, CoRunPlanned, plan_corun_turn
from planner.spun_corun_successor import exit_parallel, strikes_again
from planner.spun_corun_tiers import TurnSurface
from planner.spun_corun_known import corun_first_midi
from planner.spun_line_ahead import SEAM_PINNED
from planner.spun_line_chain import bind_solved
from planner.spun_line_corun import CoRunLiteral, corun_adapter
from planner.spun_line_problem import Known, solve
from planner.spun_line_span import Sounded, SpanLine, span_line, span_seeds
from realizer.seam_carry import empty_carry
from realizer.spun_corun import corun_window_notes
from realizer.spun_request import SpunOnset
from realizer.spun_window import SpanFrame, span_frame, window_support_seat
from register.chord_window import bar_windows
from register.span_frame import texture_of

Key = tuple[int, int]


def turn_of(*, ordered: list[FigurationSpec], k: int) -> list[FigurationSpec]:
    """The maximal run of adjacent co-run spans starting at *k*."""
    turn = [ordered[k]]
    while (len(ordered) > k + len(turn) and ordered[k + len(turn)].figure_family == FIGURE_FAMILY_CORUN
           and turn[-1].start_bar + turn[-1].bars == ordered[k + len(turn)].start_bar):
        turn.append(ordered[k + len(turn)])
    return turn


def plan_turn(*, ordered: list[FigurationSpec], k: int, plan: FormalPlan, scoring: Scoring, metre: tuple[int, int],
              sounded: Sounded, planned: Mapping[int, Mapping[int, int]], seed: int) -> CoRunPlanned:
    """The turn starting at *k*: its derivation and its spans' solved lines (module docstring)."""
    turn = turn_of(ordered=ordered, k=k)
    texture = texture_of(spec=turn[0])
    assert texture.runner_above, (f"co-run b{turn[0].start_bar}: the co-runner sounds below its runner (his ruling 3, "
                                  f"design S9; the `attack` tier reads the lower part's fourth as a dissonance)")
    reach = corun_reach_of(spec=turn[0])
    assert reach is not None and scoring.formation is not None, "a co-run turn has a reach and a formation"
    after = ordered[k + len(turn)] if k + len(turn) < len(ordered) else None
    ctx = {"plan": plan, "scoring": scoring, "metre": metre}

    def build(shape: str) -> CoRunBuild:
        literal = _literal(cell=turn[0].spun_cell, outline=shape == CORUN_OUTLINE, turn=turn, reach=reach,
                           after=after, sounded=sounded, **ctx)
        walk = breathing(table={FIGURE_FAMILY_CORUN: corun_adapter(literal=literal)})
        return _solve_turn(turn=turn, before=ordered[k - 1] if k else None, after=after, walk=walk[FIGURE_FAMILY_CORUN],
                           sounded=sounded, planned=planned, **ctx)
    return plan_corun_turn(material=texture.corun, build=build, relations=load_pair_relations(),
                           fusion_max_bars=scoring.formation.fusion_max_bars,
                           turn=(turn[0].start_bar, sum(s.bars for s in turn)), part=texture.principal)


def _literal(*, cell: GestureCell, outline: bool, turn: list[FigurationSpec], reach: tuple[int, int],
             after: FigurationSpec | None, sounded: Sounded, plan: FormalPlan, scoring: Scoring,
             metre: tuple[int, int]) -> CoRunLiteral:
    """The head's literal RHYTHM over the turn at its pace (`CoRunLiteral`): no contour is drawn (A3b.3), so the
    shape is the solve's -- a stepwise line, or under *outline* the window's chord tones only."""
    spec_of = {b: s for s in turn for b in range(s.start_bar, s.start_bar + s.bars)}
    pace = texture_of(spec=turn[0]).corun.pace
    # The relief pace walks only a bar ONE chord holds: under a mid-bar change its slower attacks can leave a chord
    # window unstated, where the co-runner must attack at every change (prelude Am/1001 bars 16 and 19, beat 2).
    walks = frozenset(b for b, c in zip(sorted(spec_of), pace)
                      if c == CORUN_FIGURE and len(bar_windows(bar=b, bar_length=plan.bar_length,
                                                               grid=plan.harmonic_grid)) == 1)
    onsets: dict[Key, tuple[Fraction, ...]] = {}
    for bar, spec in sorted(spec_of.items()):
        frame = span_frame(spec=spec, scoring=scoring, metre=metre, opens_on_root=False)
        for key, raw in _windows(frame=frame, bar=bar, cell=cell, walks=walks, plan=plan):
            onsets[key] = tuple(o for o, _d, _m, _g in raw)
    part = texture_of(spec=turn[0]).principal
    memo: dict[tuple[Fraction, int], bool] = {}

    def exit_ok(onset: SpunOnset, pos: int) -> bool:
        if (onset.onset, pos) not in memo:
            last = (onset.onset, onset.end - onset.onset, onset.window.seat.pos_midi(pos), pos % DIATONIC_DEGREE_COUNT + 1)
            memo[(onset.onset, pos)] = not exit_parallel(after=after, part=part, last=last, plan=plan,
                                                         scoring=scoring, metre=metre, sounded=sounded)
        return memo[(onset.onset, pos)]
    return CoRunLiteral(onsets=onsets, outline=outline, reach=reach, last=max(max(v) for v in onsets.values()),
                        exit_ok=exit_ok)


def _windows(*, frame: SpanFrame, bar: int, cell: GestureCell, walks: frozenset[int],
             plan: FormalPlan) -> list[tuple[Key, tuple[RawNote, ...]]]:
    """Each chord window of *bar* and the derivation's literal notes there, at the register's seats."""
    chords = bar_windows(bar=bar, bar_length=plan.bar_length, grid=plan.harmonic_grid)
    seats = tuple(window_support_seat(frame=frame, bar=bar, slot=c.slot, w=w) for w, c in enumerate(chords))
    span = ((bar - 1) * plan.bar_length, bar * plan.bar_length)
    return [((bar, w), tuple(corun_window_notes(frame=frame, bar=bar, bar_span=span, windows=chords, w=w, cell=cell,
                                                seats=seats, walk=walks, limit=span[1]))) for w in range(len(chords))]


def _solve_turn(*, turn: list[FigurationSpec], before: FigurationSpec | None, after: FigurationSpec | None,
                walk: BreathAdapter, sounded: Sounded, planned: Mapping[int, Mapping[int, int]], plan: FormalPlan, scoring: Scoring,
                metre: tuple[int, int]) -> CoRunBuild:
    """One candidate solved over the turn, walked, and judged (module docstring)."""
    local: dict = {part: dict(found) for part, found in sounded.items()}
    lines: dict[int, SpanLine] = {}
    cost: int = 0
    for i, spec in enumerate(turn):
        inner: bool = i + 1 < len(turn)
        known = Known(kind=SEAM_PINNED, first=corun_first_midi(spec=turn[i + 1], plan=plan, scoring=scoring,
                                                               metre=metre)) if inner else None
        seeds = span_seeds(before=before if i == 0 else turn[i - 1], spec=spec, sounded=local, plan=plan)
        solved = solve(spec=spec, nxt=turn[i + 1] if inner else after, plan=plan, scoring=scoring, metre=metre,
                       sounded=local, seeds=seeds if i == 0 else empty_carry(voice_count=plan.voice_count), walk=walk,
                       known=known, seeded=i == 0, planned_next=planned.get(spec.start_bar))
        assert solved.first == corun_first_midi(spec=spec, plan=plan, scoring=scoring, metre=metre), (
            f"co-run b{spec.start_bar}: the solve opened on {solved.first}, not the bar's root at the seat (the pin a "
            f"predecessor's close read, corun_known; L030)")
        line = span_line(spec=spec, scoring=scoring, plan=plan, metre=metre, sounded=local, seeds=seeds,
                         walk=bind_solved(walk=walk, solved=solved))
        missed = [lay.onset.onset for lay in line.layers if lay.pick != solved.picks[lay.onset.onset]]
        assert not missed, f"co-run b{spec.start_bar}: G stepped past the solved note at {missed} (L030, revision 4.1 F3)"
        lines[spec.start_bar] = line
        local.setdefault(line.part, {}).update(line.notes)
        cost += solved.cost
    windows = tuple((key, found) for start in sorted(lines) for key, found in sorted(lines[start].notes.items()))
    notes = [n for _key, found in windows for n in found]
    return CoRunBuild(lines=lines, windows=windows, cost=cost, surface=_surface(turn=turn, notes=notes, plan=plan, sounded=sounded,
                                                               metre=metre),
                      strikes_again=strikes_again(after=after, part=texture_of(spec=turn[0]).principal, last=notes[-1],
                                                  plan=plan, scoring=scoring, metre=metre, sounded=local))


def _surface(*, turn: list[FigurationSpec], notes: list[RawNote], plan: FormalPlan, sounded: Sounded,
             metre: tuple[int, int]) -> TurnSurface:
    """The two parts over the bar before and the turn: each part's planned notes so far, the co-run's candidate."""
    texture = texture_of(spec=turn[0])
    first, last = turn[0].start_bar, turn[-1].start_bar + turn[-1].bars - 1
    lo, end = first - 1, last * plan.bar_length

    def notes_of(part: int, wanted: range) -> list[Note]:
        return [Note(pitch=m, onset=o, duration=d, voice=part, degree=g)
                for (bar, _w), found in sorted(sounded.get(part, {}).items()) if bar in wanted for o, d, m, g in found]
    prior = notes_of(texture.principal, range(lo, lo + 1))
    start: Fraction = (lo - 1) * plan.bar_length if prior else (first - 1) * plan.bar_length
    runner = [n for n in notes_of(texture.runner, range(lo, last + 1)) if n.onset >= start]
    corun = prior + [Note(pitch=m, onset=o, duration=d, voice=texture.principal, degree=g) for o, d, m, g in notes]
    lines = tuple(start + i * plan.bar_length for i in range(round((end - start) / plan.bar_length) + 1))
    return TurnSurface(corun=tuple(corun), runner=tuple(runner), metre=metre, bar_lines=lines)
