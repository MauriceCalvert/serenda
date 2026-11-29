"""tools/research/figure_memory_report: the figure-memory reporter's readers, columns and outputs (figure_memory.md S7.2-S7.4,
S7.6: the stage's measuring tool over any composed surface; the layer chain went at M1.2).

Falsifiers first (E007). No compose and no plan: every column is pinned on hand-built input whose answer is worked out
below (the plan context and the runner geometry are stood in by the few fields each column reads), and every input the
reporter must refuse is refused -- an unknown batch sub-folder, a fault block that does not number the fault-count
line, a refused compose with no raising line, spans that do not tile the body, a `.note` whose D013 count is not its
trace's, a v0 that is not the upper voice, a runner start with no sounding note, a statement start the door plans no
note at, a breathed window's statements from its approach on (fill 1 plans none), a door that is not the
geometry's, a carry-era `LINE` plan line read as a door line, and workers left with uncapped BLAS pools.
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figure_memory_report_out as fo          # noqa: E402
import figure_memory_report_plan as fp         # noqa: E402
import figure_memory_report_read as fr         # noqa: E402
import figure_memory_report_runner as fn       # noqa: E402
from common.constants_texture import SEAT_CLASS_RUNNER, SEAT_ROLE_RUNNER   # noqa: E402
from common.domain import Note                 # noqa: E402
from common.domain_line_plan import PlannedWindow, RunnerPlan   # noqa: E402
from figure_memory_report_open import openings   # noqa: E402
from figure_memory_report_surface import weak_attacks   # noqa: E402
from figure_memory_report_vertical import d013, metric   # noqa: E402

F = Fraction
_SPUN = "spun_dialogue"
_DOT = " " + chr(0x00B7) + " "     # the plan line's statement separator (L026: code stays ASCII)


def _notes(voice: int, rows: list[tuple[float, int]], length: float = 1) -> list[Note]:
    return [Note(pitch=m, onset=F(o), duration=F(length), voice=voice, degree=1) for o, m in rows]


def _composed(v0: list[Note], v1: list[Note], faults: tuple[fr.TraceFault, ...] = ()) -> fr.Composed:
    """A two-voice 4/4 compose: only the fields the columns read."""
    return fr.Composed(folder="fixture", request=fr.Request(genre="prelude", seed=1, home_key=None), brief={},
                       metre=(4, 4), bar_len=F(1), voices={0: v0, 1: v1}, trace=(), faults=faults,
                       probe=SimpleNamespace(name="prelude_X_1"))


def check_a_batch_sub_folder_names_its_request(tmp_path: Path) -> None:
    assert fr.request_of(tmp_path / "prelude_arch_drawn_1007", seed=None) == fr.Request("prelude_arch", 1007, None)
    assert fr.request_of(tmp_path / "praeludium_D_1_violin_cello", seed=None) == fr.Request(
        "praeludium", 1, "D", {"consort": "violin_cello"})
    bundle = tmp_path / "B_006"
    bundle.mkdir()
    (bundle / fr.BUNDLE_BRIEF).write_text(json.dumps({"genre": "prelude", "home_key": "Bm", "consort": "organ"}))
    assert fr.request_of(bundle, seed=2366) == fr.Request("prelude", 2366, "Bm", {"consort": "organ"})
    with pytest.raises(AssertionError):
        fr.request_of(tmp_path / "invention_C_3", seed=None)        # a folder the batch does not name so


def check_the_fault_block_must_number_its_count_line(tmp_path: Path) -> None:
    lines = ("FAULTS  0 error \u00b7 2 warning", "  bar 8 beat 3: [warning] metric_parallels -- s and b: x",
             "  bar 28: [warning] parallel_perfect -- s and b: y")
    assert fr.trace_faults(lines, errors=0, warnings=2, where=tmp_path) == (
        fr.TraceFault("bar 8 beat 3", 8, "warning", "metric_parallels"),
        fr.TraceFault("bar 28", 28, "warning", "parallel_perfect"))
    with pytest.raises(AssertionError):
        fr.trace_faults(lines, errors=0, warnings=3, where=tmp_path)


def check_a_refused_compose_names_its_raising_line(tmp_path: Path) -> None:
    (tmp_path / fr.STDERR).write_text("Traceback\n  x\nValueError: No octave places degree 4\n")
    assert fr.refusal_of(tmp_path) == "ValueError: No octave places degree 4"
    (tmp_path / fr.STDERR).write_text("WARNING compose: seed 1 FAILED\n")
    with pytest.raises(AssertionError):
        fr.refusal_of(tmp_path)


def check_the_door_lines_are_read_from_either_trace_mode() -> None:
    lines = ("\u2502  \u2502  \u251c\u2500 plan b1 w0 third+0 s1 30", "L2s plan b8 w1 tail-1",
             f"L2s plan b9 w0 fifth+1 s1 23{_DOT}s2 25", "L2s line bar 8 beat 3 v1 G A2 -> L C3 cures nothing",
             "\u251c\u2500 b1  F.subject  -> spun_dialogue", "L2s SpunDialogue bars 1-4 in F: cell (2, -4)",
             "L2s plan b1 w0 LINE third+0 s1 30")                             # the carry's word: no door line now
    assert fp.traced_door_lines(lines) == ["plan b1 w0 third+0 s1 30", "plan b8 w1 tail-1",
                                           f"plan b9 w0 fifth+1 s1 23{_DOT}s2 25",
                                           "line bar 8 beat 3 v1 G A2 -> L C3 cures nothing"]


def check_a_corun_principal_is_a_door_line() -> None:
    """A3b's co-run principal traces `corun b.. w..` from the door: the reader keeps it, so a co-run piece's door and
    trace agree (a reader blind to it refused every swell prelude as "composed by another tree")."""
    lines = ("\u2502     \u251c\u2500 corun b20 w0 v1 C outline solved seat D3", "\u251c\u2500 b20  F.subject  -> spun_corun",
             "\u2502  \u251c\u2500 realise  spun_corun  18 v0 / 18 v1")
    assert fp.traced_door_lines(lines) == ["corun b20 w0 v1 C outline solved seat D3"]


def check_the_spans_must_tile_the_body_and_the_close_follows() -> None:
    plan = SimpleNamespace(figurations=[SimpleNamespace(start_bar=1, bars=2, figure_family=_SPUN),
                                        SimpleNamespace(start_bar=3, bars=1, figure_family="pedal")])
    assert fp.families(plan, bars=5) == {1: _SPUN, 2: _SPUN, 3: "pedal", 4: fp.CLOSE, 5: fp.CLOSE}
    plan.figurations[1].start_bar = 4                                         # a gap at bar 3
    with pytest.raises(AssertionError):
        fp.families(plan, bars=5)


# Bar 1 (spun) C5/C4 -> bar 2 (the close) D5/D4: parallel octaves whose FIRST vertical lies in the spun span.
_V0, _V1 = _notes(0, [(0, 72), (1, 74)]), _notes(1, [(0, 60), (1, 62)])
_D013 = (fr.TraceFault("bar 2", 2, "warning", "parallel_perfect"),)


def check_d013_counts_a_spun_member_by_its_first_vertical() -> None:
    span = SimpleNamespace(start_bar=1, bars=1)
    ctx = SimpleNamespace(family={1: _SPUN, 2: fp.CLOSE}, span_at=lambda bar: span if bar == 1 else None)
    got = d013(_composed(_V0, _V1, _D013), ctx)
    assert {k: got[k] for k in ("all", "spun", "within", "spun_seam", "to_close", "to_pedal")} == {
        "all": 1, "spun": 1, "within": 0, "spun_seam": 0, "to_close": 1, "to_pedal": 0}
    ctx.family = {1: "pedal", 2: fp.CLOSE}                                    # begun in a pedal: not the spun count
    assert d013(_composed(_V0, _V1, _D013), ctx)["spun"] == 0
    with pytest.raises(AssertionError):
        d013(_composed(_V0, _V1, ()), ctx)                                    # the trace reports no such fault


def check_the_metric_class_counts_the_whole_class_beside_the_reported_kind() -> None:
    got = metric(_composed(_V0, _V1, _D013))
    assert (got["class"], got["reported"], got["named"]) == (1, 0, {})       # D013 reports it; the class holds it


def check_weak_attacks_read_v0_as_the_upper_voice() -> None:
    v0, v1 = _notes(0, [(0, 72), (F(1, 4), 74), (F(1, 2), 76), (F(3, 4), 77)], F(1, 4)), _notes(1, [(0, 48)])
    assert weak_attacks(_composed(v0, v1))["held_unresolved"] == 0
    with pytest.raises(AssertionError):
        weak_attacks(_composed(_notes(0, [(0, 40)]), _notes(1, [(0, 60)])))   # v0 below v1


def _rw(bar: int, w: int, starts: tuple[F, ...], root: int) -> SimpleNamespace:
    slot = SimpleNamespace(root_pc=root)
    return SimpleNamespace(bar=bar, w=w, starts=starts, bar_start=F(bar - 1), windows=(SimpleNamespace(slot=slot),) * 2)


def check_openings_count_altered_fifths_and_barline_perfects() -> None:
    # bar 1 over C: F#5 opens (a diminished fifth), its later statement G5 (a perfect fifth, not altered); bar 2 over
    # C: G5 against C3, a compound fifth -- a barline perfect. Bar 1's F#5 against C3 is no perfect.
    v0, v1 = _notes(0, [(0, 78), (F(1, 2), 79), (1, 79)], F(1, 2)), _notes(1, [(0, 48), (1, 48)])
    rc = fn.RunnerContext(parts={0: [_rw(1, 0, (F(0), F(1, 2)), 0), _rw(2, 0, (F(1),), 0)]})
    got = openings(_composed(v0, v1), rc)
    assert {k: got[k] for k in ("runner", "runner_altered", "barline", "barline_altered", "later", "later_altered",
                                "perfect_read", "perfect")} == {
        "runner": 2, "runner_altered": 1, "barline": 2, "barline_altered": 1, "later": 1, "later_altered": 0,
        "perfect_read": 2, "perfect": 1}
    with pytest.raises(AssertionError):
        openings(_composed(v0[:1], v1), rc)                                   # a statement start that sounds nothing


def _window(start: int, pitches: list[int]) -> PlannedWindow:
    step = F(1, len(pitches))
    return PlannedWindow(klass=SEAT_CLASS_RUNNER, role=SEAT_ROLE_RUNNER, win_start=F(start), win_end=F(start + 1),
                         notes=tuple((start + k * step, step, m, 1) for k, m in enumerate(pitches)), line=None,
                         runner=RunnerPlan(seat_midi=60, shift=0, opening=2, statements=(30, 31, 32)))


def check_the_door_columns() -> None:
    # Part 0 bars 1-2: bar 1 ends on 72, bar 2 opens on 73 (a step); bar 1's statements open 60 64 67 (monotone),
    # bar 2's 73 70 75 (not).
    door = {0: {(1, 0): _window(0, [60, 62, 64, 65, 67, 72]), (2, 0): _window(1, [73, 71, 70, 69, 75, 76])}}
    starts = tuple(F(k, 3) for k in range(3))
    rc = fn.RunnerContext(parts={0: [_rw(1, 0, starts, 0), _rw(2, 0, tuple(1 + s for s in starts), 0)]})
    got = fn.door_columns(SimpleNamespace(door=door), rc)
    assert got["members"] == {"2": 2} and got["barline"] == {"read": 1, "le2": 1, "ge8": 0}
    assert got["monotone"] == {"multi_bars": 2, "ge3": 2, "ge3_monotone": 1}
    late = fn.RunnerContext(parts={0: [_rw(1, 0, (F(1, 12),), 0)]})             # a start the door plans no note at
    with pytest.raises(AssertionError, match="where the door plans no note"):
        fn.door_columns(SimpleNamespace(door=door), late)


def check_the_runner_context_is_the_doors_geometry(monkeypatch: pytest.MonkeyPatch) -> None:
    door = {0: {(1, 0): _window(0, [60, 62, 64]), (2, 0): _window(1, [65, 67, 69])}}
    ctx = SimpleNamespace(read=SimpleNamespace(brief=SimpleNamespace(metre=(4, 4)), scoring=object()),
                          plan=SimpleNamespace(figurations=[], harmonic_grid=None), door=door)
    geometry = {0: [_rw(1, 0, (F(0),), 0), _rw(2, 0, (F(1),), 0)]}
    monkeypatch.setattr(fn, "runner_windows", lambda **_kw: geometry)
    assert fn.runner_context(ctx).parts == geometry
    geometry[0] = geometry[0][:1]                                              # the geometry names one window less
    with pytest.raises(AssertionError, match="are not the runner geometry's"):
        fn.runner_context(ctx)


@dataclass(frozen=True)
class _Window:
    """A runner window's geometry, the fields `_before_breath` reads and replaces."""
    bar: int
    w: int
    starts: tuple[F, ...]


def check_a_breathed_window_keeps_only_the_statements_before_its_approach(monkeypatch: pytest.MonkeyPatch) -> None:
    # Bar 2's window under a phrase breath whose approach P is 3/2: the statement at 5/3 is the breath's, never
    # planned by fill 1, so the reporter must not ask the door for it (it plans none there).
    touch = SimpleNamespace(breath=SimpleNamespace(approach=F(3, 2)))
    door = {0: {(1, 0): SimpleNamespace(runner=object(), breath=None),
                (2, 0): SimpleNamespace(runner=object(), breath=touch)}}
    ctx = SimpleNamespace(read=SimpleNamespace(brief=SimpleNamespace(metre=(4, 4)), scoring=object()),
                          plan=SimpleNamespace(figurations=[], harmonic_grid=None), door=door)
    starts = (F(1), F(4, 3), F(5, 3))
    geometry = {0: [_Window(1, 0, (F(0), F(1, 2))), _Window(2, 0, starts)]}
    monkeypatch.setattr(fn, "runner_windows", lambda **_kw: geometry)
    got = fn.runner_context(ctx).parts[0]
    assert got[0].starts == (F(0), F(1, 2)) and got[1].starts == (F(1), F(4, 3))
    door[0][(2, 0)] = SimpleNamespace(runner=object(), breath=None)        # no breath: every statement kept
    assert fn.runner_context(ctx).parts[0][1].starts == starts


def check_pooled_ratios_come_from_pooled_counts_and_compare_marks_moves() -> None:
    a = {"status": "composed", "root": {"hit": 9, "read": 10, "rate": 0.9}, "flag": True, "sites": ["x"]}
    b = {"status": "composed", "root": {"hit": 1, "read": 2, "rate": 0.5}}
    refused = {"status": "refused", "refusal": "ValueError: x"}
    pool = fo.pooled({"a": a, "b": b, "r": refused})
    assert pool == {"root.hit": 10, "root.read": 12, "root.rate": 0.833,
                    "weak.held_unresolved_per_100_bars": None}                # never the mean of .9 and .5
    before = {"folder": "x", "pieces": {"a": a, "r": refused}, "pooled": pool}
    after = {"folder": "y", "pieces": {"a": {**a, "root": {"hit": 8, "read": 10, "rate": 0.8},
                                                            "echo": {"echo": 2}}}, "pooled": pool}
    got = fo.compare(before, after)
    assert got["only_before"] == ["r"] and got["pieces"] == {"a": {
        "echo.echo": [None, 2, None], "root.hit": [9, 8, -1], "root.rate": [0.9, 0.8, -0.1]}}
    text = fo.markdown(title="t", pieces={"r": refused}, pool=pool)
    assert "| r | REFUSED: ValueError: x |" in text


class _PoolStarted(Exception):
    """Raised by the stand-in pool: the test reads the environment its workers would inherit, then stops."""


def check_measure_caps_every_worker_at_one_blas_thread(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    import os

    import figure_memory_report as fm
    from blas_caps import BLAS_THREAD_CAPS
    (tmp_path / "piece").mkdir()
    for key in BLAS_THREAD_CAPS:
        monkeypatch.setenv(key, "8")                   # a shell that set its own pools: measure must cap them
    seen: dict[str, str] = {}

    def pool(**_kw: object) -> None:
        seen.update({key: os.environ[key] for key in BLAS_THREAD_CAPS})
        raise _PoolStarted

    monkeypatch.setattr(fm, "ProcessPoolExecutor", pool)
    with pytest.raises(_PoolStarted):
        fm.measure(tmp_path, workers=1, out=tmp_path)
    assert seen == {key: "1" for key in BLAS_THREAD_CAPS}
