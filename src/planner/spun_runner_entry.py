"""The voice-led figure ENTRY of fill 1 (docs/Tier3_Design/praeludium_figure_entry.md): for a texture whose preset
declares `figure_entry: voice_led`, each whole spun bar's opening member and leash-admitted octave, chosen over the
piece by the entry programme (`planner.figure_entry_plan`), for the runner plan to build its windows on
(`planner.spun_runner_plan`).

The rows are the whole bars of every spun span whose runner sounds ABOVE its second voice -- the figure a pattern
prelude voice-leads; a figure below and a bar the harmony splits keep the rotation's entry. Each candidate is the
figure builder's own raw geometry (`realizer.spun_bar.bar_raw_figure` on the window's trajectory seat, opened by
`realizer.spun_bar.entry_opening`), so the programme chooses among openings the runner plan builds; its octaves are
the ones the register trajectory's own leash admits off the bar's decision
(`planner.figure_register_trajectory.admitted_shifts`), and a candidate that leaves the runner's compass is not one.

Moved at M1 from `composition_model.device_schedule_entry`, which stamped the choice on every span
(`GaitVariant.figure_entries`) for the span render to read: the runner plan now records it on the bar's runner
window (`RunnerPlan`: its opening member and shift), and the render emits the plan.

Across a PHRASE BREATH (stage BR, the BR design's S4.4) every bar whose downbeat lies in the breath's (P, barline] is
a FREE entry (`EntryBar.free`): the programme prices none of those barlines, neither the one into a landing bar (its
approach and landing no longer sound the raw figures the price reads) nor the one after the release.
"""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from fractions import Fraction

from common.constants_figuration import FIGURE_FAMILY_PARALLEL
from common.constants_texture import FIGURE_ENTRY_VOICE_LED
from common.domain_breath import PhraseBreath
from common.domain_figure_entry import FIGURE_ENTRY_MEMBERS, FigureEntry
from common.domain_note import Note
from planner.figure_entry_plan import EntryBar, plan_figure_entries
from planner.figure_register_trajectory import BarSeat, admitted_shifts
from planner.spun_runner_geometry import RunnerWindow, seat
from planner.texture_preset_load import load_texture_preset
from realizer.spun_bar import bar_raw_figure, entry_opening
from theory.metre import bar_length as metre_bar_length


def texture_is_voice_led(*, texture: str) -> bool:
    """Whether the brief's *texture* plans its runner's entries voice-led (`leaping_bass_2v`): each whole runner-above
    bar's member and octave chosen in fill 1 (`plan_entries`), after the breath plan."""
    return load_texture_preset(name=texture).figure_entry == FIGURE_ENTRY_VOICE_LED


def plan_entries(*, parts: Mapping[int, list[RunnerWindow]], seats: Mapping[int, BarSeat],
                 metre: tuple[int, int], breaths: Sequence[PhraseBreath]) -> dict[int, FigureEntry]:
    """The chosen entry of every whole runner-above bar of the piece, keyed by absolute bar (none: an empty plan).
    A bar whose downbeat a phrase breath of *breaths* frees is a FREE entry (`free_bars`)."""
    free = free_bars(breaths=breaths, bar_length=metre_bar_length(metre=metre))
    rows = sorted((EntryBar(bar=rw.bar, candidates=_candidates(rw=rw, bar_seat=seats[rw.bar]), free=rw.bar in free)
                   for rws in parts.values() for rw in rws if _voice_led(rw)), key=lambda row: row.bar)
    return plan_figure_entries(bars=rows, metre=metre) if rows else {}


def free_bars(*, breaths: Sequence[PhraseBreath], bar_length: Fraction) -> frozenset[int]:
    """The bars whose downbeat lies in a breath's (P, barline] (the BR design's S4.4, critique 2 build m1): RA's
    entry-after-breath licence, "a resting hand repositions free" -- the approach and the landing no longer sound the
    raw figures the barline's price reads, and the bar after the release follows a silence."""
    return frozenset(bar for b in breaths for bar in range(int(b.approach // bar_length) + 2,
                                                           int(b.barline // bar_length) + 2)
                     if b.approach < (bar - 1) * bar_length <= b.barline)


def _voice_led(rw: RunnerWindow) -> bool:
    """Whether *rw* is a row: a whole bar whose runner sounds above its second voice."""
    assert rw.frame.spec.figure_family != FIGURE_FAMILY_PARALLEL, (
        f"span at bar {rw.frame.spec.start_bar}: the parallel family opens its figure on the root for its shadow's "
        f"sake (#0329), and a voice-led entry over it is not designed -- a voice_led texture cannot wear it")
    return rw.frame.texture.runner_above and rw.whole


def _candidates(*, rw: RunnerWindow, bar_seat: BarSeat) -> tuple[tuple[FigureEntry, tuple[Note, ...]], ...]:
    """Each leash-admitted (member, octave) of the bar with its raw figure, sorted, members outer and octaves inner
    (the programme's tie order); a candidate with a note outside the runner's compass is not one."""
    f = rw.frame
    out: list[tuple[FigureEntry, tuple[Note, ...]]] = []
    for member in FIGURE_ENTRY_MEMBERS:
        for shift in admitted_shifts(seat=bar_seat):
            raw = sorted(bar_raw_figure(
                spec=f.spec, cell=f.cell, fig_base=seat(rw, shift), up=f.up, down=f.down, fig_inst=f.fig_inst,
                bar=rw.bar, bar_start=rw.bar_start, bar_end=rw.bar_end, metre=f.metre, pos_midi=f.pos_midi,
                slot=rw.windows[rw.w].slot, opening_offset=entry_opening(
                    runner_is_foundation=f.runner_is_foundation, opens_on_root=False, member=member)))
            pitches = [m for _o, _d, m, _g in raw]
            if pitches and f.fig_inst.sounding_low <= min(pitches) and max(pitches) <= f.fig_inst.sounding_high:
                out.append((FigureEntry(member=member, shift=shift), tuple(
                    Note(pitch=m, onset=o, duration=d, voice=rw.part, degree=g) for o, d, m, g in raw)))
    return tuple(out)
