"""L030 (operator ruling 2026-08-21): a statement-clean but episode-infeasible
subject is REJECTED, not rendered in a degraded organum mode. When no transform
pair admits a clean JOINT solve against the pinned leader (even at a full-octave
follower window), the renderer THROWS at source -- the former #0069 leader-aware
organum fallback (solo follower, hard blocks off) is deleted. A degrade-and-
continue is forbidden; the piece fails loudly so the infeasibility is fixed at
source (subject draw / register seat), never papered over in the render.

Falsifiable: if the organum fallback were reinstated, forcing every joint solve
to fail would render a full (degraded) episode and no exception would be raised,
so the pytest.raises below would fail."""

from fractions import Fraction

import pytest

import episode.episode_renderer as er
from common.domain import (
    EpisodeSpec,
    HarmonicGrid,
    HarmonicSlot,
    PairedSkeleton,
)
from common.testing.service_fakes import RaisingCounterpointSolver
from counterpoint_solver import DEFAULT_COUNTERPOINT_SOLVER
from common.testing.scoring_builders import a_keyboard_scoring
from episode.render_solve import _SOFT_KNOT_WINDOWS
from episode.solver_infeasibility import SolveDeath, VoiceAtDeath
from episode.solver_types import SolverConfig, SolverResult
from tracer import NullTracer

METRE: tuple[int, int] = (4, 4)
BL: Fraction = Fraction(1)


def _grid(end: Fraction) -> HarmonicGrid:
    return HarmonicGrid(slots=(
        HarmonicSlot(
            start=Fraction(0), end=end, local_key="C", function="T",
            numeral="I", root_pc=0, chord_pcs=frozenset({0, 4, 7}),
            raised_natural_pcs=frozenset(), is_dominant_prep=False,
        ),
    ))


def _skeleton() -> PairedSkeleton:
    return PairedSkeleton(
        upper_degrees=(5, 4, 3, 2),
        upper_durations=(
            Fraction(1, 4), Fraction(1, 4), Fraction(1, 4), Fraction(1, 4),
        ),
        upper_pitch_levels=(0, -1, -2, -3),
        lower_degrees=(1, 2, 3),
        lower_durations=(Fraction(1, 4), Fraction(1, 4), Fraction(1, 2)),
        lower_pitch_levels=(0, 1, 2),
        total_duration=Fraction(1),
        source="kopfmotiv",
        lower_onset_offset=Fraction(0),
    )


def _spec() -> EpisodeSpec:
    return EpisodeSpec(
        start_bar=1,
        bars=4,
        from_key="C",
        to_key="C",
        lead_voice=0,
        follower_voice=1,
        skeleton=_skeleton(),
        transposition_interval=-1,
        repetition_count=2,
        fragmentation_schedule=(4, 4),
        transform_schedule=("original", "original"),
        follower_transform_schedule=("original", "original"),
        register={0: (60, 84), 1: (45, 67)},
        opening_octave={0: 5, 1: 4},
        target_pitch_level=(0, 0),
    )


class _ForceInfeasibleSolver:
    """The soft-cost solver for every SINGLE voice, but the JOINT pair solve
    always infeasible -- reproducing the 'leader fine, follower joint-infeasible'
    pathology THROUGH the injected CounterpointSolver port. Under L030 this must
    now REJECT (throw), where it once fell back to organum."""

    def solve_voice(
        self, *, config: SolverConfig, **kw: object,
    ) -> SolverResult | None:
        return DEFAULT_COUNTERPOINT_SOLVER.solve_voice(config=config, **kw)

    def solve_pair(
        self, *, config: SolverConfig, **kw: object,
    ) -> tuple[SolverResult, SolverResult] | None:
        return None


def check_infeasible_joint_solve_rejects_not_organum() -> None:
    """Forcing every JOINT solve to fail must REJECT the piece with an explained
    throw (L030) -- not render a degraded organum. The joint failure is forced by
    INJECTING a CounterpointSolver whose solve_pair always returns None
    (solve_voice stays the real soft-cost solve). The message names the
    infeasibility and points the fix at source."""
    with pytest.raises(AssertionError, match="REJECTED"):
        er.render_episode(
            spec=_spec(),
            scoring=a_keyboard_scoring(),
            bar_length=BL,
            metre=METRE,
            harmonic_grid=_grid(end=Fraction(4)),
            solver=_ForceInfeasibleSolver(),
        )


# The death a solver reports for the leader's solo solve in the fixture below: three surviving states
# all sounding pl -1, the one candidate pl -1, every transition vetoed as a re-strike.
_LEADER_DEATH: SolveDeath = SolveDeath(
    onset=Fraction(1, 4), beat="weak", states=3,
    voices=(VoiceAtDeath(attacks=True, candidates=(-1,), sounding=(-1,)),),
    vetoes=(("repeat", 3),),
)
_WHY: str = "Why each path declined, in the order tried:"


class _LeaderDeathSolver:
    """Every leader solo solve is infeasible and REPORTS where it emptied (`_LEADER_DEATH`) through
    the `infeasible_out` list the renderer must thread; the joint solve is never reached."""

    def solve_voice(
        self, *, config: SolverConfig, infeasible_out: list[SolveDeath] | None = None,
        **kw: object,
    ) -> SolverResult | None:
        assert infeasible_out is not None, "the renderer did not thread infeasible_out"
        infeasible_out.append(_LEADER_DEATH)
        return None

    def solve_pair(
        self, *, config: SolverConfig, **kw: object,
    ) -> tuple[SolverResult, SolverResult] | None:
        assert False, "an infeasible leader must skip its transform, never reach the joint solve"


_UNSPELLABLE: str = (
    "  plain certified arpeggio: declined -- a slot's chord is not spellable in the frame key")


def _secondary_dominant_grid(end: Fraction) -> HarmonicGrid:
    """One V/V slot (D-F#-A in C). Its F# lies outside the C-major frame the certified arpeggio
    spells a modulating rep in, so the arpeggio cannot seat and every rep reaches the transform
    loop -- where the diatonic `_grid` lets the arpeggio seat every rep."""
    return HarmonicGrid(slots=(
        HarmonicSlot(
            start=Fraction(0), end=end, local_key="C", function="D",
            numeral="V/V", root_pc=2, chord_pcs=frozenset({2, 6, 9}),
            raised_natural_pcs=frozenset({5}), is_dominant_prep=False,
        ),
    ))


def _declined_lines(*, solver: object, grid: HarmonicGrid) -> list[str]:
    """The refusal's per-path lines for the fixture episode rendered through *solver* on *grid*."""
    with pytest.raises(AssertionError, match="REJECTED") as refused:
        er.render_episode(
            spec=_spec(), scoring=a_keyboard_scoring(), bar_length=BL,
            metre=METRE, harmonic_grid=grid, solver=solver,
        )
    text: str = str(refused.value)
    assert _WHY in text, f"the refusal names no declining path:\n{text}"
    return text.split(_WHY)[1].strip("\n").splitlines()


def _transform_blocks(lines: list[str]) -> list[tuple[str, list[str]]]:
    """The transform declines after the carrier line, as (kind, fact lines): every line is consumed
    by exactly one block -- a leader solo decline carries its knots and one strict-solve line, a
    joint decline both voices' knots and one line per soft-knot window."""
    heads: list[int] = [i for i, line in enumerate(lines) if line.startswith("  transform ")]
    assert heads and heads[0] == 0, lines
    blocks: list[tuple[str, list[str]]] = []
    for head, end in zip(heads, heads[1:] + [len(lines)]):
        kind: str = "leader" if lines[head].endswith(": leader solo solve: infeasible") else "joint"
        assert kind == "leader" or lines[head].endswith(": joint pair solve: infeasible"), lines
        facts: int = 2 if kind == "leader" else 2 + len(_SOFT_KNOT_WINDOWS)
        assert end - head == 1 + facts, (head, lines)
        blocks.append((kind, lines[head + 1:end]))
    return blocks


def check_a_rejected_free_tail_names_its_knots_and_every_window() -> None:
    """FALSIFIABLE (D003, #0377): the directed free tail's rejection names its one path, both
    voices' pinned knots, and what the solver reported at each soft-knot window (this fake reports
    nothing). The old rejection said only that the tail was infeasible."""
    lines: list[str] = _declined_lines(solver=_ForceInfeasibleSolver(), grid=_grid(end=Fraction(4)))
    assert lines[0] == "  directed free tail: joint pair solve: infeasible", lines
    assert lines[1].startswith("    leader knots: pl ") and lines[2].startswith("    follower knots: pl "), lines
    assert lines[3:] == [
        f"    follower knot window {w}: the solver reported no emptied column"
        for w in _SOFT_KNOT_WINDOWS], lines


def check_a_rejected_rep_names_every_path_that_declined() -> None:
    """FALSIFIABLE (D003, #0377): a rep no path realises names each path in the order tried -- the
    certified arpeggio and why it declined, then for every transform pair the leader solo solve or
    the joint pair solve, with the pinned knots and one line per attempt. The old rejection said
    only that no transform worked."""
    lines: list[str] = _declined_lines(
        solver=_ForceInfeasibleSolver(), grid=_secondary_dominant_grid(end=Fraction(4)))
    assert lines[0] == _UNSPELLABLE, lines
    blocks: list[tuple[str, list[str]]] = _transform_blocks(lines[1:])
    assert blocks, lines
    for kind, facts in blocks:
        assert facts[0].startswith("    leader knots: pl "), (kind, facts)
        if kind == "joint":
            assert facts[1].startswith("    follower knots: pl "), facts
            assert all(f.endswith("the solver reported no emptied column") for f in facts[2:]), facts


def check_a_rejected_rep_names_where_the_leader_solo_solve_emptied() -> None:
    """FALSIFIABLE (D003, #0377): an infeasible leader names its pinned knots and the solver's
    report -- the candidates, what the surviving states sounded, and the veto that emptied the
    column -- for every transform, so the property that refused the piece is on the refusal."""
    lines: list[str] = _declined_lines(
        solver=_LeaderDeathSolver(), grid=_secondary_dominant_grid(end=Fraction(4)))
    assert lines[0] == _UNSPELLABLE, lines
    blocks: list[tuple[str, list[str]]] = _transform_blocks(lines[1:])
    assert blocks and all(kind == "leader" for kind, _ in blocks), lines
    for _, (knots, strict) in blocks:
        assert knots.startswith("    leader knots: pl "), knots
        assert strict.startswith("    strict solve: search emptied at bar 1 "), strict
        assert strict.endswith(
            "(weak beat) with 3 surviving state(s): leader attacks pl {-1} after sounding pl {-1}; "
            "vetoed by repeat 3"), strict


class _CapturingTracer(NullTracer):
    """Records every decision line, so a test can read WHICH path realised each rep -- the only
    place a REALISED rep reports itself (a refused one is named by the rejection message)."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def trace_decision(self, line: str) -> None:
        self.lines.append(line)


_REALISED: str = "): realised by "


def check_every_realised_rep_names_the_path_that_realised_it() -> None:
    """FALSIFIABLE (D003, #0377, #0439): a rep the renderer REALISES traces its bar, rep index,
    the episode's skeleton source, how much of the skeleton the fragment used, the SPAN it
    advances over, and the path that seated it. Without it a composing seed cannot be read
    against a refused one -- the gap that made #0377's first confirming run uninformative -- and
    without the span a hole cannot be attributed to the rep that owns it, since a statement span
    is not a bar (#0439 measured holes per BAR and so could not name the rep). Remove the
    `_realised` wrapper and no line carries 'realised by', so this fails."""
    tracer: _CapturingTracer = _CapturingTracer()
    notes = er.render_episode(
        spec=_spec(), scoring=a_keyboard_scoring(), bar_length=BL, metre=METRE,
        harmonic_grid=_grid(end=Fraction(4)), tracer=tracer,
    )
    assert notes, "the fixture episode must render, else there is no realised rep to name"
    realised: list[str] = [line for line in tracer.lines if _REALISED in line]
    assert len(realised) == _spec().repetition_count, tracer.lines
    for r, line in enumerate(realised):
        head, path = line.split(_REALISED)
        assert head == (
            f"L2e Episode bar {r + 1} (rep {r}, kopfmotiv skeleton, 4 of 4 skeleton notes, "
            f"span {r * BL}-{(r + 1) * BL}"), line
        assert path, f"the rep names no realising path: {line}"


def check_the_two_transform_attempts_are_named_apart() -> None:
    """FALSIFIABLE (#0377): the back-off tries the SCHEDULED pair, then original/original. When the
    schedule already names `original` -- this fixture's case, and #0377's control rep -- the two
    pairs are IDENTICAL, and the refusal listed two lines with the same transform names, which
    reads as one entry written twice rather than two genuine attempts. Each attempt now names its
    position in the back-off. Drop the position and the two headings collide, so this fails."""
    assert _spec().transform_schedule[0] == _spec().follower_transform_schedule[0] == "original", (
        "this fixture must schedule original/original at rep 0 -- the case where both back-off "
        "pairs are the same pair")
    lines: list[str] = _declined_lines(
        solver=_LeaderDeathSolver(), grid=_secondary_dominant_grid(end=Fraction(4)))
    heads: list[str] = [line for line in lines if line.startswith("  transform ")]
    assert len(heads) == len(set(heads)) == 2, heads
    assert "original/original (scheduled):" in heads[0], heads
    assert "original/original (back-off):" in heads[1], heads


def check_render_episode_routes_solves_through_the_injected_solver() -> None:
    """FALSIFIABLE (Phase 4d): injecting a solver whose solve_voice asserts makes
    render_episode raise on the leader's first solve -- proof the renderer reaches
    the INJECTED CounterpointSolver, not the module-level solve_episode_voice. If
    the port were inert (the renderer still called solve_episode_voice directly),
    the real solver would run and no assert would fire."""
    with pytest.raises(AssertionError, match="wrong solver"):
        er.render_episode(
            spec=_spec(),
            scoring=a_keyboard_scoring(),
            bar_length=BL,
            metre=METRE,
            harmonic_grid=_grid(end=Fraction(4)),
            solver=RaisingCounterpointSolver(),
        )
