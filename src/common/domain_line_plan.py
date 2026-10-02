"""The LINE PLAN: every planned note of every spun chord window, per part, with its seat class, role and provenance
(docs/Tier3_Design/figure_memory.md S3.5, S4.5). Plain frozen data (L022), read by the render, so it lives in
`common/` (A009) and imports nothing from `checker/` or `planner/`: a `PieceFault` field would close the cycle
`common.domain` -> `domain_plan` -> here -> `checker.piece_checker_faults` -> `common.domain`.

Keyed like the lane door (`common.domain_lane.LaneDoor`): part -> (bar, window index) -> `PlannedWindow`, so a
part's memory is its own line in time order and follows it across a carrier swap. Fill 1 (the runner,
`planner.spun_runner_plan`) and fill 2 (the principal, `planner.spun_lines`) write it; `planner.spun_line_door`
stamps it and asserts each fill complete. `RawNote` has its one home here (L017). A window a phrase breath touches
carries the breath's `BreathTouch` (stage BR.1, `common.domain_breath`) and, holding its landing, lands there jointly.

The closed sets the types assert are cross-module vocabulary and live in `common.constants_texture`: the principal's
solvers (`LINE_SOLVERS`) and what a residual's `blocked_by` names (`LINE_BLOCKS`: S4.3's protections bracketed by the
kernel's own blockers).
"""
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction

from common.constants_figuration import DIATONIC_DEGREE_COUNT, FIGURE_FAMILY_CORUN, SPUN_FIGURE_FAMILIES
from common.constants_piece import MIDI_DATA_MAX, MIDI_DATA_MIN
from common.domain_breath import BreathTouch
from common.constants_texture import (
    LINE_BLOCKS,
    LINE_SOLVERS,
    SEAT_CLASS_PRINCIPAL,
    SEAT_CLASS_RUNNER,
    SEAT_ROLE_COMPANION,
    SEAT_ROLE_HELD,
    SEAT_ROLE_RUNNER,
)

# The pre-spelling note every figuration family emits: (onset, duration, natural MIDI, 1-based degree).
RawNote = tuple[Fraction, Fraction, int, int]

_WINDOW_ROLES: frozenset[str] = frozenset({SEAT_ROLE_RUNNER, SEAT_ROLE_COMPANION, SEAT_ROLE_HELD})


def _midi(*pitches: int) -> bool:
    return all(type(p) is int and MIDI_DATA_MIN <= p <= MIDI_DATA_MAX for p in pitches)


@dataclass(frozen=True)
class MemberRef:
    """One `metric_parallels` member as plain data: the checker's address (the onset it is reported at, the voice
    pair) and its four SOUNDING pitches `(a1, b1, a2, b2)`, the arguments of `is_metric_parallel_pair` -- L judges
    the sounding surface (figure_memory.md A.0 R33), so they are the pitches the checker's FAULTS line spells."""
    onset: Fraction
    voices: tuple[int, int]
    pitches: tuple[int, int, int, int]

    def __post_init__(self) -> None:
        assert len(self.voices) == 2 and len(set(self.voices)) == 2 and min(self.voices) >= 0 and len(
            self.pitches) == 4 and _midi(*self.pitches), f"member {self}: two distinct voices and four MIDI pitches"


@dataclass(frozen=True)
class Residual:
    """A member L left uncured, and the first protection, in `LINE_BLOCKS`' order (S4.3's, bracketed by the
    kernel's own blockers), by which every cure is excluded."""
    member: MemberRef
    blocked_by: str

    def __post_init__(self) -> None:
        assert self.blocked_by in LINE_BLOCKS, (
            f"residual {self.member}: blocked_by {self.blocked_by!r} is not one of {LINE_BLOCKS}")


@dataclass(frozen=True)
class Departure:
    """One onset where L's note differs from G's, with the members its run of departures cures: G's note as it
    sounds in G's span (`reference_midi`) and L's (`planned_midi`, the window's note, which a departure sounds
    natural: it is spelling-neutral, figure_memory.md A.0 R33)."""
    onset: Fraction
    reference_midi: int
    planned_midi: int
    cures: tuple[MemberRef, ...]

    def __post_init__(self) -> None:
        assert _midi(self.reference_midi, self.planned_midi) and self.reference_midi != self.planned_midi, (
            f"departure at {self.onset}: G {self.reference_midi} and L {self.planned_midi} are two distinct MIDI notes")


@dataclass(frozen=True)
class LinePlan:
    """The principal's provenance: whose ranker G is, which solver, and L's departures and residuals; on a CO-RUN
    window (A3b, design S3.8) its `statement` (its statements at the register seat, as a runner window records its own)
    and `corun` (the bar's class and the turn's choice: its derivation, any tie drawn among, every veto)."""
    family: str
    solver: str
    departures: tuple[Departure, ...]
    residuals: tuple[Residual, ...]
    statement: "RunnerPlan | None" = None
    corun: str | None = None

    def __post_init__(self) -> None:
        assert self.family in SPUN_FIGURE_FAMILIES and self.solver in LINE_SOLVERS, (
            f"line plan: family {self.family!r} / solver {self.solver!r} outside {sorted(SPUN_FIGURE_FAMILIES)} / "
            f"{sorted(LINE_SOLVERS)}")
        assert self.solver == "planned" or not (self.departures or self.residuals), (
            f"a greedy {self.family} window is G's own line: it has no departure and no residual")
        assert (self.statement is None) == (self.corun is None) == (self.family != FIGURE_FAMILY_CORUN), (
            f"line plan ({self.family}): a co-run window carries its statement and its choice, and no other does")


@dataclass(frozen=True)
class RunnerPlan:
    """The runner's provenance (S3.5): the window's planned root and its bar's octave shift, the window's first
    statement's opening member, and the anchor (a diatonic position) each statement STARTING in it opens on -- a
    develop window records its first alone, the rosalia marching on from it. A TAIL window starts none: `()` and no
    opening."""
    seat_midi: int
    shift: int
    opening: int | None
    statements: tuple[int, ...]

    def __post_init__(self) -> None:
        assert _midi(self.seat_midi) and type(self.shift) is int, (
            f"runner plan {self}: a seat or shift that is no integer note")
        assert (self.opening is None) == (self.statements == ()), (
            f"runner plan {self}: an opening member exactly when a statement starts in the window")
        assert self.opening is None or (type(self.opening) is int and 0 <= self.opening < DIATONIC_DEGREE_COUNT), (
            f"runner plan {self}: the opening is a diatonic offset over the root")
        assert all(type(p) is int for p in self.statements), (
            f"runner plan {self}: each statement's anchor is a diatonic position")


@dataclass(frozen=True)
class PlannedWindow:
    """One part's notes in one chord window, its class and role copied from the span's `SeatRole`, with its
    class's provenance: `runner` iff the class is runner, `line` iff principal. A secondary waits for KB3, and a
    T seat never has a window. `breath` is the phrase breath touching the window (stage BR: fill 1 sets the runner's,
    fill 2 copies it onto the principal's), None elsewhere; a window holding its landing lands there jointly
    (`BreathTouch.landed`: its last note sounds at the landing to the release, attacked as its part attacks)."""
    klass: str
    role: str
    win_start: Fraction
    win_end: Fraction
    notes: tuple[RawNote, ...]
    runner: RunnerPlan | None
    line: LinePlan | None
    breath: BreathTouch | None = None

    def __post_init__(self) -> None:
        tag: str = f"{self.klass} window [{self.win_start}, {self.win_end})"
        assert self.klass in (SEAT_CLASS_RUNNER, SEAT_CLASS_PRINCIPAL) and self.role in _WINDOW_ROLES, (
            f"{tag}: role {self.role!r}: a window is a runner's or a principal's, R, C or H (a secondary waits for "
            f"KB3, a T seat rests)")
        assert (self.runner is not None) == (self.klass == SEAT_CLASS_RUNNER) and (self.line is not None) == (
            self.klass == SEAT_CLASS_PRINCIPAL), f"{tag}: provenance {self.runner or self.line} is not its class's"
        assert self.win_start < self.win_end and self.notes and [n[0] for n in self.notes] == sorted(
            n[0] for n in self.notes), f"{tag}: a positive window holding onset-ordered notes, got {self.notes}"
        assert all(self.win_start <= o < self.win_end and d > 0 and _midi(m) and 1 <= g <= DIATONIC_DEGREE_COUNT
                   for o, d, m, g in self.notes), f"{tag}: a note outside the window, or no note: {self.notes}"
        sounding: dict[Fraction, int] = {o: m for o, _d, m, _g in self.notes}
        assert self.line is None or all(sounding.get(d.onset) == d.planned_midi for d in self.line.departures), (
            f"{tag}: a departure names no planned note of its window: {self.line}")
        assert self.breath is None or not self.win_start <= self.breath.breath.landing < self.win_end or (
            self.breath.landed(onset=self.notes[-1][0], end=self.notes[-1][0] + self.notes[-1][1],
                               held=self.role == SEAT_ROLE_HELD)), (
            f"{tag}: the breath of bar {self.breath.breath.bar} lands at {self.breath.breath.landing} and releases at "
            f"{self.breath.breath.release}, but the window's last note {self.notes[-1]} does not sound there unbroken "
            f"to the release, attacked at the landing (the thinning comma's arrival; a held voice's own strike): the "
            f"fill that wrote the window must build its landing at source (BR design S6)")


# The line-plan door: part -> (bar, window index) -> window, stamped read-only on every span's carrier.
LinePlanDoor = Mapping[int, Mapping[tuple[int, int], PlannedWindow]]
