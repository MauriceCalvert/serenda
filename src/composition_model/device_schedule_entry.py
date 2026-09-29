"""The figure ENTRY stamp (docs/Tier3_Design/praeludium_figure_entry.md): for a texture whose preset declares
`figure_entry: voice_led`, plan each whole spun bar's opening member and octave (`planner.figure_entry_plan`) and
carry the plan on every span (`GaitVariant.figure_entries`, per absolute bar), where the span renderer reads it for
the figure alone -- the second voice's seat stays the trajectory's.

It runs LAST in `device_schedule_stamps.stamp_spans`: a bar's candidates are built on the runner the planned texture
seats and in the rhythm the relief stamp drew. The rows are the whole bars of every spun span whose runner sounds
ABOVE its second voice -- the figure a pattern prelude voice-leads; a figure below and a bar the harmony splits keep
the rotation's entry. Each candidate is the render's own raw geometry (`realizer.spun_bar.bar_raw_figure` on the
seat `register.support_seat.figure_seat` names, opened by `realizer.spun_bar.entry_opening`), so the plan chooses
among openings the render builds; its octaves are the ones the register trajectory's own leash admits
(`planner.figure_entry_plan.admitted_shifts`), and a candidate that leaves the runner's compass is not one.
"""
from dataclasses import dataclass, replace
from fractions import Fraction

from common.constants import FIGURE_FAMILY_PARALLEL, SPUN_FIGURE_FAMILIES
from common.constants_figuration import DIATONIC_DEGREE_COUNT
from common.constants_texture import FIGURE_ENTRY_VOICE_LED
from common.domain import FigurationSpec, HarmonicGrid, HarmonicSlot, Instrument, ResolvedBrief, Scoring
from common.domain_figure_entry import FIGURE_ENTRY_MEMBERS, FigureEntry
from common.domain_note import Note
from common.domain_seat_targets import SeatTargets
from planner.figure_entry_plan import EntryBar, admitted_shifts, plan_figure_entries
from planner.figure_register_trajectory import BarSeat, plan_bar_seats
from planner.texture_preset_load import load_texture_preset
from realizer.spun_bar import bar_raw_figure, entry_opening
from register.chord_window import bar_windows
from register.seat_window import cell_reach
from register.skeleton import key_pos_midi
from register.span_frame import texture_of
from register.support_seat import figure_seat
from theory.metre import bar_length


@dataclass(frozen=True)
class _Runner:
    """One span's figure geometry, as the span renderer builds it (`realizer.spun_gesture._span_frame`)."""
    spec: FigurationSpec
    voice: int
    fig_inst: Instrument
    up: int
    down: int
    foundation: bool             # the runner is the formation's foundation part: it opens on the root
    metre: tuple[int, int]


def stamp_figure_entries(
    *, figurations: list[FigurationSpec], pre_stamp: list[FigurationSpec], harmonic_grid: HarmonicGrid,
    scoring: Scoring, brief: ResolvedBrief, total_bars: int, seat_targets: SeatTargets,
) -> list[FigurationSpec]:
    """*figurations* with the entry plan on every span, or unchanged where the preset's entry is the rotation.
    *pre_stamp* is the span set the register trajectory was planned from, re-read for each bar's seat decision."""
    if load_texture_preset(name=brief.texture).figure_entry != FIGURE_ENTRY_VOICE_LED:
        return figurations
    bar_len: Fraction = bar_length(metre=brief.metre)
    seated: dict[int, BarSeat] = plan_bar_seats(
        figurations=pre_stamp, harmonic_grid=harmonic_grid, scoring=scoring, bar_length=bar_len,
        total_bars=total_bars, seat_targets=seat_targets)
    rows: list[EntryBar] = sorted(
        (row for spec in figurations if _voice_led(spec=spec)
         for row in _span_rows(runner=_runner(spec=spec, scoring=scoring, metre=brief.metre), grid=harmonic_grid,
                               bar_len=bar_len, seated=seated)),
        key=lambda row: row.bar)
    chosen: dict[int, FigureEntry] = plan_figure_entries(bars=rows, metre=brief.metre) if rows else {}
    entries: tuple[FigureEntry | None, ...] = tuple(chosen.get(bar) for bar in range(1, total_bars + 1))
    return [replace(fg, gait_variant=replace(fg.gait_variant, figure_entries=entries)) for fg in figurations]


def _voice_led(*, spec: FigurationSpec) -> bool:
    """Whether *spec* is a spun span whose runner sounds above its second voice: the rows the plan chooses for."""
    if spec.figure_family not in SPUN_FIGURE_FAMILIES or spec.spun_cell is None:
        return False
    assert spec.figure_family != FIGURE_FAMILY_PARALLEL, (
        f"span at bar {spec.start_bar}: the parallel family opens its figure on the root for its shadow's sake "
        f"(#0329), and a voice-led entry over it is not designed -- a voice_led texture cannot wear it")
    return texture_of(spec=spec).runner_above


def _runner(*, spec: FigurationSpec, scoring: Scoring, metre: tuple[int, int]) -> _Runner:
    voice: int = texture_of(spec=spec).runner
    assert scoring.formation is not None and spec.gait_variant is not None, (
        f"span at bar {spec.start_bar}: the entry plan reads the formation's foundation and the stamped register "
        f"trajectory; score the piece from its formation and stamp the trajectory first")
    up, down = cell_reach(spec.spun_cell.intervals)
    return _Runner(spec=spec, voice=voice, fig_inst=scoring.assignments[voice], up=up, down=down,
                   foundation=voice == scoring.formation.foundation(), metre=metre)


def _span_rows(
    *, runner: _Runner, grid: HarmonicGrid, bar_len: Fraction, seated: dict[int, BarSeat],
) -> list[EntryBar]:
    """Every whole bar of the runner's span as the plan's row."""
    spec: FigurationSpec = runner.spec
    rows: list[EntryBar] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        bounds: tuple[Fraction, Fraction] = ((bar - 1) * bar_len, bar * bar_len)
        window = bar_windows(bar=bar, bar_length=bar_len, grid=grid)[0]
        if (window.win_start, window.win_end) != bounds:
            continue
        seat: BarSeat = seated[bar]
        assert seat.chosen == spec.gait_variant.register_targets[bar - 1], (
            f"bar {bar}: the re-read seat decision chose root {seat.chosen}, the stamped trajectory "
            f"{spec.gait_variant.register_targets[bar - 1]} -- plan the entries from the spans the trajectory read")
        rows.append(EntryBar(bar=bar, candidates=_candidates(
            runner=runner, bar=bar, bounds=bounds, slot=window.slot, seat=seat)))
    return rows


def _candidates(
    *, runner: _Runner, bar: int, bounds: tuple[Fraction, Fraction], slot: HarmonicSlot, seat: BarSeat,
) -> tuple[tuple[FigureEntry, tuple[Note, ...]], ...]:
    """Each leash-admitted (member, octave) of the bar with its raw figure, sorted, members outer and octaves inner
    (the plan's tie order); a candidate with a note outside the runner's compass is not one."""
    spec: FigurationSpec = runner.spec
    fig_base: int = figure_seat(slot=slot, spec=spec, bar=bar, frame_key=spec.from_key, fig_inst=runner.fig_inst,
                                up=runner.up, down=runner.down)
    out: list[tuple[FigureEntry, tuple[Note, ...]]] = []
    for member in FIGURE_ENTRY_MEMBERS:
        for shift in admitted_shifts(seat=seat):
            raw = sorted(bar_raw_figure(
                spec=spec, cell=spec.spun_cell, fig_base=fig_base + DIATONIC_DEGREE_COUNT * shift, up=runner.up,
                down=runner.down, fig_inst=runner.fig_inst, bar=bar, bar_start=bounds[0], bar_end=bounds[1],
                metre=runner.metre, pos_midi=key_pos_midi(spec.from_key), slot=slot,
                opening_offset=entry_opening(runner_is_foundation=runner.foundation, opens_on_root=False,
                                             member=member)))
            pitches: list[int] = [m for _o, _d, m, _g in raw]
            low, high = runner.fig_inst.sounding_low, runner.fig_inst.sounding_high
            if pitches and low <= min(pitches) and max(pitches) <= high:
                out.append((FigureEntry(member=member, shift=shift), tuple(
                    Note(pitch=m, onset=o, duration=d, voice=runner.voice, degree=g) for o, d, m, g in raw)))
    return tuple(out)
