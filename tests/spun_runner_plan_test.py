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
- the seat is the window's trajectory seat moved by its bar's shift: a voice-led bar's `seat_midi` carries its shift;
- a PHRASE BREATH (stage BR; both pieces breathe) rides on exactly the windows it touches: today's figure
  stops at its approach P, the statements recorded are those starting before P, and from P the window holds the
  breath, landing and releasing together (the gesture's own anatomy is phrase_breath_runner_test's).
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


def _limit(rw: RunnerWindow, window: PlannedWindow) -> Fraction:
    """Where today's figure stops in the window: its phrase breath's approach P, else the barline."""
    return rw.bar_end if window.breath is None else window.breath.breath.approach


def _starts(rw: RunnerWindow, window: PlannedWindow) -> list[Fraction]:
    """The statements starting in the window before its limit -- the ones it records."""
    return [s for s in rw.starts if s < _limit(rw, window)]


@_PIECES
def check_the_door_covers_every_runner_window_one_shift_per_bar(genre: str, seed: int) -> None:
    """Every window `runner_windows` names is planned, and no other; a window starting no statement before its limit
    (a tail window, or one a breath reaches at or before its first statement) holds no opening and no anchor, every
    other window both; every window of one (part, bar) holds one shift."""
    paired = _paired(_read(genre, seed))
    assert paired and all((not _starts(rw, w)) == (w.runner.opening is None) == (w.runner.statements == ())
                          for rw, w in paired), "a window starting no statement before its limit records none"
    shifts: dict[tuple[int, int], set[int]] = {}
    for rw, w in paired:
        shifts.setdefault((rw.part, rw.bar), set()).add(w.runner.shift)
    assert all(len(s) == 1 for s in shifts.values()), shifts
    if genre == "prelude":
        assert any(not rw.starts for rw, _w in paired), "Eb_5's split bars hold tail windows"


def _planned(rw: RunnerWindow, window: PlannedWindow) -> tuple[int, ...] | None:
    """The anchors the window's statements were PLANNED on (M1c, the carry), None for a develop window (its rosalia
    marches from its member) or a window starting none."""
    return None if rw.frame.spec.spun_develop or not window.runner.statements else window.runner.statements


@_PIECES
def check_every_window_holds_its_carried_figure_up_to_its_limit(genre: str, seed: int) -> None:
    """The door's notes are the figure builder's on the window's PLANNED anchors (M1c) at its shift and opening, its
    limit the barline or the breath's approach P -- the snap, the weave and the B3 refit tails (the bar's earlier
    windows on their own planned anchors) included (Eb_5), the carried entries and the develop marches (G_4); a
    window starting at or after P holds none of it."""
    paired = _paired(_read(genre, seed))
    by = {(rw.part, rw.bar, rw.w): (rw, w) for rw, w in paired}
    moved = [(rw.part, rw.bar, rw.w) for rw, w in paired
             if [n for n in w.notes if n[0] < _limit(rw, w)] != ([] if rw.bounds[0] >= _limit(rw, w) else sorted(
                 today_notes(rw, w.runner.shift, _opening(rw, w), _limit(rw, w), anchors=_planned(rw, w),
                             earlier_anchors={k: _planned(*by[(rw.part, rw.bar, k)]) for k in range(rw.w)}),
                 key=lambda n: n[0]))]
    assert moved == []


@_PIECES
def check_a_breath_reaches_exactly_the_windows_it_touches_and_lands_in_them(genre: str, seed: int) -> None:
    """Each of the plan's phrase breaths (both pieces breathe) rides on exactly its runner's windows overlapping
    [P, barline); from P their notes are the breath's: in time order, nothing sounding in the release, the last ending
    at it (the landing held unbroken -- `PlannedWindow`'s own invariant). MUST REJECT a breath note before P or past
    the release."""
    read = _read(genre, seed)
    paired = _paired(read)
    breaths = read.plan.breath_plan.breaths
    assert breaths, "both pieces run past 30 s of motion before a suitable phrase end"
    for b in breaths:
        touched = [(rw, w) for rw, w in paired if w.breath is not None and w.breath.breath == b]
        assert touched and {(rw.part, rw.bar, rw.w) for rw, _w in touched} == {
            (rw.part, rw.bar, rw.w) for rw, _w in paired if touched[0][0].part == rw.part
            and rw.bounds[1] > b.approach and rw.bounds[0] < b.barline}
        gesture = [n for _rw, w in touched for n in w.notes if n[0] >= b.approach]
        assert gesture and [n[0] for n in gesture] == sorted(n[0] for n in gesture)
        assert gesture[-1][0] + gesture[-1][1] == b.release and all(o + d <= b.release for o, d, _m, _g in gesture)


@_PIECES
def check_a_state_window_records_its_rungs_a_develop_window_its_first_anchor(genre: str, seed: int) -> None:
    """Each statement starting in a state window before its limit opens on a kept rung of the window's rotation at its
    shift and member (M1c: the carry chooses among them; Eb_5's rotation carry keeps the rotation's own order); a
    develop window records the anchor its first statement opens on, alone."""
    paired = _paired(_read(genre, seed))
    develop = [(rw, w) for rw, w in paired if rw.frame.spec.spun_develop and rw.starts]
    for rw, w in paired:
        if not _starts(rw, w):
            continue
        if rw.frame.spec.spun_develop:
            assert w.runner.statements == (first_anchor(rw, w.runner.shift, w.runner.opening),), (rw.bar, rw.w)
            continue
        rot = rotation(rw, w.runner.shift, w.runner.opening)
        assert len(w.runner.statements) == len(_starts(rw, w)) and set(w.runner.statements) <= set(rot), (rw.bar, rw.w)
    if genre == "praeludium":
        assert develop, "G_4 holds develop windows"


@_PIECES
def check_the_seat_carries_its_bars_shift(genre: str, seed: int) -> None:
    """`seat_midi` is the trajectory seat moved by the bar's shift; the carry shifts no bar of Eb_5 (its leash and
    pins admit none worth a seam) and some bar of G_4 (the voice-led preset)."""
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
