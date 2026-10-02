"""One span's second-voice SOLVE, assembled (stage M1w, the design C3's S2-S6): the span's onsets ahead
(`planner.spun_line_ahead`), their facts (`planner.spun_line_facts`), the candidates through the WRAPPED family (the
breath's filtered sets, the apex cap), the pinned picks, the state-free costs, the first onset's seeded veto, and the
close -- then the exact solve (`planner.spun_line_skeleton.solve_span`). The solved notes come back keyed by onset,
the order G and L read first (`spun_line_peer.solved_order`, `spun_line_bass.bass_order`).

The close (C3 S3): at a KNOWN successor (`seam`: a swap or an unpinned continuation, solved first) the part's next
note and the other part's are known, D013 is hard across the seam and the class is read at its grid points; at a
PINNED successor the next note is the plan's own pinned pick; elsewhere the close is open. A span whose last window
lands a breath released before the barline closes FREED (no melodic charge, C3 S5.3).
"""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any
from dataclasses import dataclass
from fractions import Fraction

from common.constants_figuration import FIGURE_FAMILY_LEAPBASS
from common.constants_piece import PIECE_OCTAVE_SEMITONES
from common.domain import FigurationSpec, FormalPlan, Note, Scoring
from planner.phrase_breath_line import BreathAdapter
from planner.spun_line_ahead import (SEAM_PINNED, SEAM_SWAP, ahead_windows, first_runner_note, lead_in, rock_seed,
                                     span_onsets, successor_kind, successor_window)
from planner.spun_line_facts import ROW_PINNED, SpanFacts, span_facts
from planner.spun_line_memo import seam_grid
from planner.spun_line_moves import entry_charge
from planner.spun_line_peer import pinned_pick
from planner.spun_line_profile import LineProfile
from planner.spun_line_runner import RunnerLine, runner_lines
from planner.spun_line_skeleton import solve_span
from planner.spun_line_solve_types import Close, Problem, SeamCheck
from planner.spun_line_span import Sounded
from planner.spun_line_gates import breath_refused
from planner.spun_line_tiers import free_cost, midis_of
from realizer.seam_carry import SeamCarry
from realizer.spun_breath_veto import breath_vetoed
from realizer.spun_request import SpunOnset, SpunWindow
from realizer.spun_vertical import clears_the_figure, parallel_veto, veto_lines
from register.span_frame import texture_of
from theory.metre import beat_length
from theory.metre_beats import subdivision_length


@dataclass(frozen=True)
class Known:
    """A known successor's seam (C3 S3): its kind and the successor's solved first note (MIDI)."""
    kind: str
    first: int


@dataclass(frozen=True)
class Solved:
    """One span's solved second voice: its notes by onset, its first note (MIDI) a predecessor's close reads, and the
    solve's encoded cost (a co-run turn sums its spans' to choose its derivation, A3b.2)."""
    picks: Mapping[Fraction, int]
    first: int
    cost: int


def _freed(window: SpunWindow) -> bool:
    touch = window.breath
    return touch is not None and touch.breath.release < touch.breath.barline and window.bounds[1] == touch.breath.barline


def _seam_check(*, onsets: tuple[SpunOnset, ...], runs: tuple[RunnerLine, RunnerLine], other: int | None,
                metre: tuple[int, int]) -> SeamCheck:
    """The checks at a known or planned successor: the other part's note across the seam, the runner's last note
    before it, and the seam memo's grid points."""
    run, hear = runs
    seam: Fraction = onsets[-1].end
    before = [t for t in [onsets[-1].onset, *run.attacks_between(onsets[-1].onset, seam)] if run.at(t) is not None]
    steps = (beat_length(metre=metre), subdivision_length(metre=metre))
    return SeamCheck(other_next=other, runner_before=run.at(max(before)) if before else None,
                     grid=seam_grid(onsets=onsets, hear=hear, run=run, seam=seam, steps=steps))


def _close(*, spec: FigurationSpec, nxt: FigurationSpec | None, ctx: dict[str, Any], onsets: tuple[SpunOnset, ...],
           runs: tuple[RunnerLine, RunnerLine], known: Known | None, last: SpunWindow,
           planned_next: Mapping[int, int] | None) -> Close:
    """The span's close (module docstring)."""
    texture = texture_of(spec=spec)
    if known is not None:
        sounded: Sounded = ctx["sounded"]
        mine: int | None = first_runner_note(sounded=sounded, part=texture.principal, bar=nxt.start_bar)
        theirs: int | None = first_runner_note(sounded=sounded, part=texture.runner, bar=nxt.start_bar)
        term, other = (mine, known.first) if known.kind == SEAM_SWAP else (known.first, theirs)
        return Close(term=term, freed=_freed(last), seam=_seam_check(onsets=onsets, runs=runs, other=other,
                                                                      metre=ctx["metre"]),
                     hand_over=known.kind == SEAM_SWAP)
    if planned_next is not None and texture.principal in planned_next:
        return Close(term=planned_next[texture.principal], freed=_freed(last), seam=_seam_check(
            onsets=onsets, runs=runs, other=planned_next.get(texture.runner), metre=ctx["metre"]))
    term = None
    if spec.figure_family != FIGURE_FAMILY_LEAPBASS and successor_kind(spec=spec, nxt=nxt, **ctx) == SEAM_PINNED:
        window, first = successor_window(nxt=nxt, **ctx)
        term = window.seat.pos_midi(pinned_pick(ctx["walk"].onset(window=window, j=0, onsets=first),
                                                frame=ctx["plan"].register_frame))
    return Close(term=term, freed=_freed(last), seam=None)


def _first_ok(*, onset: SpunOnset, cands: tuple[int, ...], walk: BreathAdapter, seeded: bool) -> frozenset[int]:
    """The first onset's positions the real seeded D013 veto and BR's own veto admit (the walk's own reads)."""
    figure, seed = veto_lines(window=onset.window, seeded=seeded)
    veto = parallel_veto(runner=figure, second=list(seed))
    role = walk.role_of(onset=onset) if onset.window.breath is not None else None
    part: int = onset.window.part
    keep = [q for q in cands if not veto(Note(pitch=onset.window.seat.pos_midi(q), onset=onset.onset,
                                               duration=onset.end - onset.onset, voice=part, degree=0))
            and not (seeded and breath_vetoed(onset=onset, role=role, picks=(), pos=q))]
    return frozenset(keep)


def solve(*, spec: FigurationSpec, nxt: FigurationSpec | None, plan: FormalPlan, scoring: Scoring,
          metre: tuple[int, int], sounded: Sounded, seeds: SeamCarry, walk: BreathAdapter, known: Known | None,
          seeded: bool, planned_next: Mapping[int, int] | None) -> Solved:
    """*spec*'s second voice, solved (module docstring); *seeded* False for a chain's later span (unseeded)."""
    texture = texture_of(spec=spec)
    ctx: dict[str, Any] = {"plan": plan, "scoring": scoring, "metre": metre, "sounded": sounded, "walk": walk}
    ahead = ahead_windows(spec=spec, tails=(seeds.tail(voice=texture.runner), seeds.tail(voice=texture.principal)), **ctx)
    onsets: tuple[SpunOnset, ...] = span_onsets(ahead=ahead, walk=walk)
    profile: LineProfile | None = walk.profile
    assert profile is not None, (
        f"{spec.figure_family} span at bar {spec.start_bar}: a SOLVED family's adapter carries its line profile "
        f"(planner.spun_line_profile); the peer, the drawn bass and the co-run set one")
    runs = runner_lines(spec=spec, sounded=sounded, runner=texture.runner, grid=plan.harmonic_grid)
    facts: SpanFacts = span_facts(onsets=onsets, run=runs[0], hear=runs[1], metre=metre,
                                  drawn=[profile.drawn(n) for n in onsets])
    struck = _struck(onsets=onsets, run=runs[0])
    cands = tuple(tuple(walk.candidates(onset=n)) for n in onsets)
    midis = midis_of(onsets=onsets, cands=cands)
    entry: int | None = lead_in(sounded=sounded, part=texture.principal, bar=spec.start_bar)
    pins = [profile.pinned(n) if row == ROW_PINNED else None for n, row in zip(onsets, facts.rows)]
    problem = Problem(
        facts=facts, cands=cands, midis=tuple(midis),
        free=tuple({q: free_cost(facts=facts, i=i, pos=q, midi=midis[i][q], pin=pins[i], walk=walk, profile=profile,
                                 struck=struck[i])
                    + (entry_charge(lead_in=entry, midi=midis[i][q], profile=profile) if i == 0 else 0)
                    for q in cands[i]} for i in range(len(onsets))),
        lead=tuple({q: _lead(onset=n, pos=q, midi=midis[i][q], pin=pins[i]) for q in cands[i]}
                   for i, n in enumerate(onsets)),
        first_ok=_first_ok(onset=onsets[0], cands=cands[0], walk=walk, seeded=seeded),
        hard_class=tuple(_carried(walk=walk, onset=n) for n in onsets),
        close=_close(spec=spec, nxt=nxt, ctx=ctx, onsets=onsets, runs=runs, known=known, last=ahead[-1][0],
                     planned_next=planned_next),
        profile=profile, part=texture.principal, bar=spec.start_bar,
        rock=rock_seed(sounded=sounded, part=texture.principal, bar=spec.start_bar) if profile.rocks else ())

    def refused(i: int, pp: int, q: int) -> bool:
        return breath_refused(walk=walk, prev=onsets[i - 1], onset=onsets[i], prev_midi=midis[i - 1][pp],
                              prev_pos=pp, pos=q)
    path, cost = solve_span(problem, refused)
    return Solved(picks={n.onset: p for n, p in zip(onsets, path)}, first=midis[0][path[0]], cost=cost)


def _struck(*, onsets: tuple[SpunOnset, ...], run: RunnerLine) -> list[tuple[int, bool] | None]:
    """Each onset's runner note ATTACKED at the same instant (as written, the pitches every candidate is read in) and
    whether the runner TREATS it -- approached and left by step, its own passing or neighbour note (A3b.3; Bach's
    co-runs, design revision 5 S0 item 3) -- else None: the co-run's `attack` and `diss` read it
    (`spun_line_tiers.free_cost`)."""
    attacked: frozenset[Fraction] = frozenset(run.offs)
    return [(run.at(n.onset), run.treated(n.onset)) if n.onset in attacked else None for n in onsets]


def _lead(*, onset: SpunOnset, pos: int, midi: int, pin: int | None) -> tuple[int, int, int]:
    """The three leading state-free tiers the pruning reads: (pinned, clear, rub)."""
    window = onset.window
    clear: int = int(not clears_the_figure(midi=midi, clear_midi=window.clear_midi, fig_is_upper=window.runner_above))
    return int(pin is not None and pos != pin), clear, int(midi % PIECE_OCTAVE_SEMITONES in onset.rub_pcs)  # lawcheck: L028 midi -> pitch class


def _carried(*, walk: BreathAdapter, onset: SpunOnset) -> bool:
    """A carried breath principal's on-beat note: its metric member is BR's hard veto (C3 S5.1)."""
    role = walk.role_of(onset=onset) if onset.window.breath is not None else None
    return role is not None and role.chord
