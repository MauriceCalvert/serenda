"""planner.spun_runner_plan: FILL 1 of the line plan, the runner, in TODAY's mode (docs/Tier3_Design/figure_memory.md
S3.1, S3.5; his answer 2026-10-01, "Land without the carry": the rotation, or a `voice_led` preset's planned entry).

Read through the plan mirror (`tools/nvoice_plan_read.plan_read`, planning only, no render) on two Q1 pieces: Eb_5 (the
prelude's rotation, 2/4 on the half-bar clock, whose split bars hold tail windows) and G_4 (the praeludium's voice-led
entry, over develop spans):
- the door covers exactly the runner windows `runner_windows` names, one shift per (part, bar);
- a TAIL window starts no statement: no opening, no anchor;
- every window holds today's figure (`spun_runner_geometry.today_notes`) at its own shift and opening; a state
  window's anchors are its rotation's in turn (`rotation`), a develop window records its first anchor alone
  (`first_anchor`), the rosalia marching on from it;
- the seat is the window's trajectory seat moved by its bar's shift: a voice-led bar's `seat_midi` carries its shift.
Must-reject (synthetic): a runner-alone span of the parallel family is refused at plan.
"""
import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from nvoice_plan_read import PlanRead, plan_read  # noqa: E402

from common.constants_figuration import DIATONIC_DEGREE_COUNT  # noqa: E402
from common.constants_texture import FIGURE_ENTRY_VOICE_LED  # noqa: E402
from common.domain import FigurationSpec, GestureCell, HarmonicGrid  # noqa: E402
from common.domain_line_plan import PlannedWindow  # noqa: E402
from common.testing.dto_builders import a_figuration_spec, a_slot, a_textured, a_variant  # noqa: E402
from common.testing.scoring_builders import a_keyboard_scoring  # noqa: E402
from planner.spun_runner_geometry import RunnerWindow, first_anchor, rotation, seat, today_notes  # noqa: E402
from planner.spun_runner_plan import runner_windows  # noqa: E402
from planner.texture_preset_load import load_texture_preset  # noqa: E402
from realizer.spun_bar import entry_opening  # noqa: E402

_PIECES = pytest.mark.parametrize("genre, seed", [("prelude", 5), ("praeludium", 4)], ids=["Eb_5", "G_4"])
_OCTAVE: int = 12


def _read(genre: str, seed: int) -> PlanRead:
    read = plan_read(genre, seed, None)
    assert read.refusal is None, read.refusal
    return read


def _paired(read: PlanRead) -> list[tuple[RunnerWindow, PlannedWindow]]:
    """Every runner window `runner_windows` names beside the door's, asserting the door holds exactly those."""
    plan, brief = read.plan, read.brief
    door = plan.figurations[0].gait_variant.line_plan
    assert door is not None, "fill 1 stamps the door on every span of a spun plan"
    parts = runner_windows(figurations=plan.figurations, grid=plan.harmonic_grid, scoring=read.scoring,
                           metre=brief.metre)
    held = {part: {key for key, w in windows.items() if w.runner is not None} for part, windows in door.items()}
    assert {part: {(rw.bar, rw.w) for rw in rws} for part, rws in parts.items()} == {
        part: keys for part, keys in held.items() if keys}, "the door holds exactly fill 1's runner windows"
    return [(rw, door[part][(rw.bar, rw.w)]) for part, rws in parts.items() for rw in rws]


def _opening(rw: RunnerWindow, window: PlannedWindow) -> int:
    """The member the window's figure opens on: its plan's, or on a tail window the rotation's own (a bar the
    harmony splits is never a voice-led row)."""
    if window.runner.opening is not None:
        return window.runner.opening
    return entry_opening(runner_is_foundation=rw.frame.runner_is_foundation, opens_on_root=rw.frame.opens_on_root,
                         member=None)


@_PIECES
def check_the_door_covers_every_runner_window_one_shift_per_bar(genre: str, seed: int) -> None:
    """Every window `runner_windows` names is planned, and no other; a tail window holds no opening and no anchor,
    every other window both; every window of one (part, bar) holds one shift."""
    paired = _paired(_read(genre, seed))
    assert paired and all((not rw.starts) == (w.runner.opening is None) == (w.runner.statements == ())
                          for rw, w in paired), "a tail window, and only a tail window, starts no statement"
    shifts: dict[tuple[int, int], set[int]] = {}
    for rw, w in paired:
        shifts.setdefault((rw.part, rw.bar), set()).add(w.runner.shift)
    assert all(len(s) == 1 for s in shifts.values()), shifts
    if genre == "prelude":
        assert any(not rw.starts for rw, _w in paired), "Eb_5's split bars hold tail windows"


@_PIECES
def check_every_window_holds_todays_figure(genre: str, seed: int) -> None:
    """The door's notes are today's figure builder's at the window's shift and opening -- the snap, the weave and the
    B3 refit tails included (Eb_5), the voice-led entries and the develop marches (G_4)."""
    paired = _paired(_read(genre, seed))
    moved = [(rw.part, rw.bar, rw.w) for rw, w in paired
             if w.notes != tuple(sorted(today_notes(rw, w.runner.shift, _opening(rw, w)), key=lambda n: n[0]))]
    assert moved == []


@_PIECES
def check_a_state_window_records_its_rotation_a_develop_window_its_first_anchor(genre: str, seed: int) -> None:
    """Each statement starting in a state window opens on the rotation's next anchor; a develop window records the
    anchor its first statement opens on, alone."""
    paired = _paired(_read(genre, seed))
    develop = [(rw, w) for rw, w in paired if rw.frame.spec.spun_develop and rw.starts]
    for rw, w in paired:
        if not rw.starts:
            continue
        if rw.frame.spec.spun_develop:
            assert w.runner.statements == (first_anchor(rw, w.runner.shift, w.runner.opening),), (rw.bar, rw.w)
            continue
        rot = rotation(rw, w.runner.shift, w.runner.opening)
        assert w.runner.statements == tuple(rot[s % len(rot)] for s in range(len(rw.starts))), (rw.bar, rw.w)
    if genre == "praeludium":
        assert develop, "G_4 holds develop windows"


@_PIECES
def check_the_seat_carries_its_bars_shift(genre: str, seed: int) -> None:
    """`seat_midi` is the trajectory seat moved by the bar's shift; the rotation preset never shifts, the voice-led
    preset shifts some bar of G_4."""
    read = _read(genre, seed)
    paired = _paired(read)
    assert all(w.runner.seat_midi == rw.frame.pos_midi(seat(rw, w.runner.shift)) == rw.frame.pos_midi(
        rw.base + DIATONIC_DEGREE_COUNT * w.runner.shift) for rw, w in paired)
    assert all(w.runner.seat_midi - rw.frame.pos_midi(rw.base) == _OCTAVE * w.runner.shift for rw, w in paired)
    shifted = {rw.bar for rw, w in paired if w.runner.shift}
    voice_led = load_texture_preset(name=read.brief.texture).figure_entry == FIGURE_ENTRY_VOICE_LED
    assert bool(shifted) == voice_led, (read.brief.texture, sorted(shifted))


def _spans(*, family: str, tacet: bool) -> list[FigurationSpec]:
    cell = GestureCell(intervals=(1, 1, 1), durations=(Fraction(1, 4),) * 4)
    spec = replace(a_figuration_spec(start_bar=1, bars=1, lead_part=0, gait_variant=a_variant(register_targets=(72,))),
                   spun_cell=cell, figure_family=family)
    return [a_textured(spec=spec, scoring=a_keyboard_scoring(), tacet=tacet)]


def _windows(spans: list[FigurationSpec]) -> dict[int, list[RunnerWindow]]:
    return runner_windows(figurations=spans, grid=HarmonicGrid(slots=(a_slot(),)), scoring=a_keyboard_scoring(),
                          metre=(4, 4))


def check_a_runner_alone_parallel_span_is_refused_at_plan() -> None:
    """Must-reject: its figure opens on the root for its shadow's sake and its solo option is unstated. The same span
    under its shadow plans; the moving peer alone plans."""
    assert _windows(_spans(family="spun_parallel", tacet=False))
    assert _windows(_spans(family="spun_dialogue", tacet=True))
    with pytest.raises(AssertionError, match=r"runner-alone option is unstated -- refused at plan"):
        _windows(_spans(family="spun_parallel", tacet=True))
