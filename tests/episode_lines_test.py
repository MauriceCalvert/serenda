"""M3a (output/nvoice_parts/m3/design.md S3.9): the plan-time episode stage, its door, its recording tracer, the
emitter and its tripwire, the refusal replay, and the carrier-role rule. None of these composes; the byte identity of
the restatement is proved by Q1 against a tree without it (S3.10), never by a test here."""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction
from types import SimpleNamespace

import pytest

import driver_pipeline
from common.domain import Note
from common.domain_episode_line import EpisodeLine, EpisodeSeams
from common.testing.dto_builders import a_brief, a_episode_spec, a_pair, a_plan
from episode.render_carrier_frame import carrier_is_leader
from planner import episode_cascades as ec
from planner import episode_lines as el
from tracer_buffer import TraceRecording

_SEAMS = EpisodeSeams(prev_seam=None, next_seam=None, arrival=(), departure=(), entry_seam=(), neighbours=())
_W = Fraction(1)


def _note(onset: Fraction, voice: int, pitch: int = 60, duration: Fraction = Fraction(1, 4)) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1)


def _door(*, start_bar: int = 1, notes: tuple[Note, ...] = (), trace: tuple[str, ...] = (),
          seams: EpisodeSeams = _SEAMS) -> EpisodeLine:
    return EpisodeLine(start_bar=start_bar, onset=(start_bar - 1) * _W, end=(start_bar + 1) * _W, notes=notes,
                       tail_span=None, seams=seams, trace=trace)


# --- the door -------------------------------------------------------------------------------------------------------
def check_a_note_past_the_door_end_is_refused() -> None:
    with pytest.raises(AssertionError, match="R016"):
        _door(notes=(_note(Fraction(7, 4), 0, duration=Fraction(1, 2)),))


def check_notes_out_of_order_are_refused() -> None:
    with pytest.raises(AssertionError, match="non-decreasing"):
        _door(notes=(_note(Fraction(1, 4), 0), _note(Fraction(0), 1)))


def check_a_bar_before_the_first_is_refused() -> None:
    with pytest.raises(AssertionError, match="1-based"):
        EpisodeLine(start_bar=0, onset=Fraction(0), end=_W, notes=(), tail_span=None, seams=_SEAMS, trace=())


def check_a_device_d_chord_on_one_key_is_a_door() -> None:
    """MUST PASS (M3A-1): the real note and its pseudo-third double share (onset, voice)."""
    real, double = _note(Fraction(1, 2), 1, pitch=42), _note(Fraction(1, 2), 1, pitch=57)
    assert _door(notes=(real, double)).notes == (real, double)


# --- the recording ----------------------------------------------------------------------------------------------------
class _Sink:
    def __init__(self) -> None:
        self.calls: list[tuple[str, object]] = []

    def trace_decision(self, line: str) -> None:
        self.calls.append(("decision", line))

    def trace_render_span(self, *, spec: object, notes: list[Note], plan: object) -> None:
        self.calls.append(("span", spec))


def check_a_recording_replays_its_calls_in_order() -> None:
    rec = TraceRecording()
    rec.trace_decision("a")
    rec.trace_render_span(spec="s", notes=[], plan=None)
    rec.trace_decision(line="b")
    sink = _Sink()
    rec.replay(sink)
    assert sink.calls == [("decision", "a"), ("span", "s"), ("decision", "b")]


def check_a_door_recording_holds_decisions_only() -> None:
    rec = TraceRecording()
    rec.trace_decision("a")
    assert rec.decision_lines() == ("a",)
    rec.trace_render_span(spec="s", notes=[], plan=None)
    with pytest.raises(AssertionError, match="decision lines only"):
        rec.decision_lines()


# --- the stage's guard and its one-to-one door -----------------------------------------------------------------------
def _g(spec, *, bl: Fraction = _W) -> ec.EpisodeG:
    ctx = SimpleNamespace(episode_onset=(spec.start_bar - 1) * bl + spec.start_offset,
                          episode_end=(spec.start_bar - 1 + spec.bars) * bl)
    rec = TraceRecording()
    rec.trace_decision(f"L2e bar {spec.start_bar}")
    return ec.EpisodeG(spec=spec, cascade=SimpleNamespace(ctx=ctx, tail_span=None), notes=(), seams=_SEAMS,
                       recording=rec)


def _stage(monkeypatch: pytest.MonkeyPatch, plan, *, pair=None, brief=None) -> list[object]:
    called: list[object] = []

    def fake(**kw):
        called.append(kw["plan"])
        return tuple(_g(e) for e in sorted(kw["plan"].episodes, key=lambda e: e.start_bar))

    monkeypatch.setattr(el, "episode_cascades", fake)
    out = el.plan_episode_lines(plan=plan, scoring=None, brief=brief or a_brief(), pair=pair, model=None, tracer=None)
    return [out, called]


def check_a_plan_with_no_episode_is_returned_unchanged(monkeypatch: pytest.MonkeyPatch) -> None:
    plan = a_plan(episodes=[])
    out, called = _stage(monkeypatch, plan)
    assert out is plan and not called


def check_a_woven_plan_is_returned_unchanged(monkeypatch: pytest.MonkeyPatch) -> None:
    """A woven plan CARRIES episodes; the weave lays them, so the cascade never runs on it."""
    monkeypatch.setattr(el, "is_woven", lambda **_kw: True)
    plan = a_plan(voice_count=3, episodes=[a_episode_spec(start_bar=3)])
    out, called = _stage(monkeypatch, plan, pair=a_pair())
    assert out is plan and not called


def check_a_three_voice_plan_with_a_two_line_pair_keeps_its_episodes(monkeypatch: pytest.MonkeyPatch) -> None:
    """MUST NOT short-circuit: the voice count does not key the switch, the pair's complex does."""
    plan = a_plan(voice_count=3, episodes=[a_episode_spec(start_bar=5), a_episode_spec(start_bar=2)])
    out, called = _stage(monkeypatch, plan, pair=a_pair())
    assert called and [d.start_bar for d in out.episode_lines] == [2, 5]
    assert out.episode_lines[0].trace == ("L2e bar 2",)


def check_two_episodes_on_one_bar_are_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    plan = a_plan(episodes=[a_episode_spec(start_bar=3), a_episode_spec(start_bar=3)])
    with pytest.raises(AssertionError, match="share a start bar"):
        _stage(monkeypatch, plan)


def check_a_plan_already_carrying_doors_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    plan = replace(a_plan(episodes=[a_episode_spec(start_bar=3)]), episode_lines=(_door(start_bar=3),))
    with pytest.raises(AssertionError, match="runs once"):
        _stage(monkeypatch, plan)


# --- the emitter ----------------------------------------------------------------------------------------------------
class _Tracer(_Sink):
    pass


def _emit(monkeypatch: pytest.MonkeyPatch, plan, *, sounding: EpisodeSeams = _SEAMS) -> list[tuple[str, object]]:
    monkeypatch.setattr(driver_pipeline, "planned_stamp_pitches", lambda **_kw: ())
    monkeypatch.setattr(driver_pipeline, "episode_seam_inputs",
                        lambda **_kw: SimpleNamespace(record=lambda: sounding))
    tracer = _Tracer()
    notes: list[Note] = []
    driver_pipeline._render_episodes(plan=plan, spans=[], brief=a_brief(), pair=None, scoring=None, bl=_W,
                                     all_notes=notes, tracer=tracer)
    return tracer.calls


def check_each_door_s_lines_precede_its_span_in_time_order(monkeypatch: pytest.MonkeyPatch) -> None:
    eps = [a_episode_spec(start_bar=5), a_episode_spec(start_bar=2)]
    plan = replace(a_plan(episodes=eps), episode_lines=(_door(start_bar=2, trace=("x", "y")),
                                                         _door(start_bar=5, trace=("z",))))
    calls = _emit(monkeypatch, plan)
    assert [c[0] for c in calls] == ["decision", "decision", "span", "decision", "span"]
    assert [c[1] for c in calls if c[0] == "decision"] == ["x", "y", "z"]
    assert [c[1].start_bar for c in calls if c[0] == "span"] == [2, 5]


def check_a_plan_missing_its_doors_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    plan = a_plan(episodes=[a_episode_spec(start_bar=2)])
    with pytest.raises(AssertionError, match="skipped the plan-time stage"):
        _emit(monkeypatch, plan)


def check_the_tripwire_refuses_seams_the_surface_does_not_state(monkeypatch: pytest.MonkeyPatch) -> None:
    plan = replace(a_plan(episodes=[a_episode_spec(start_bar=2)]), episode_lines=(_door(start_bar=2),))
    moved = replace(_SEAMS, arrival=((0, 72),))
    with pytest.raises(AssertionError, match="L030"):
        _emit(monkeypatch, plan, sounding=moved)


# --- the refusal ----------------------------------------------------------------------------------------------------
def check_a_refusal_replays_today_s_trace_and_propagates_unchanged(monkeypatch: pytest.MonkeyPatch) -> None:
    """The stamps' lines, the first episode's lines and span, then the refusing episode's history -- and the
    exception itself, unchanged."""
    boom = AssertionError("rep 2 refused")

    def stamps(**kw):
        kw["tracer"].trace_decision("stamp")
        return []

    def cascade(**kw):
        kw["tracer"].trace_decision(f"ep{kw['spec'].start_bar} rep1")
        if kw["spec"].start_bar == 5:
            raise boom
        return SimpleNamespace(ctx=None, tail_span=None)

    monkeypatch.setattr(ec, "stamp_notes", stamps)
    monkeypatch.setattr(ec, "planned_stamp_pitches", lambda **_kw: ())
    monkeypatch.setattr(ec, "plan_spans", lambda **_kw: [])
    monkeypatch.setattr(ec, "episode_seam_inputs", lambda **_kw: SimpleNamespace(
        prev_seam=None, next_seam=None, arrival={}, departure={}, entry_seam={}, neighbours=(),
        onset=Fraction(0), end=Fraction(1), record=lambda: _SEAMS))
    monkeypatch.setattr(ec, "cascade_episode", cascade)
    monkeypatch.setattr(ec, "finalise_episode", lambda **_kw: [])
    tracer = _Tracer()
    plan = a_plan(episodes=[a_episode_spec(start_bar=5), a_episode_spec(start_bar=2)])
    with pytest.raises(AssertionError) as raised:
        ec.episode_cascades(plan=plan, scoring=None, brief=a_brief(), pair=None, model=None, tracer=tracer)
    assert raised.value is boom
    assert [c[1] if c[0] == "decision" else ("span", c[1].start_bar) for c in tracer.calls] == [
        "stamp", "ep2 rep1", ("span", 2), "ep5 rep1"]


# --- the carrier's role ---------------------------------------------------------------------------------------------
def _role(*, prep: bool = False, transposition: int = 0, sequence: int = 0, onset: Fraction = Fraction(0)) -> bool:
    spec = SimpleNamespace(transposition_interval=transposition, sequence_step=sequence)
    ctx = SimpleNamespace(spec=spec, bar_length=_W)
    frame = SimpleNamespace(is_prep_rep=prep, rep_onset=onset)
    return carrier_is_leader(ctx=ctx, frame=frame)


def check_the_leader_carries_on_an_even_bar_and_the_follower_on_an_odd_one() -> None:
    assert _role(onset=Fraction(0)) is True
    assert _role(onset=Fraction(3, 2)) is False


def check_a_prep_rep_a_modulating_episode_and_a_sequence_panel_keep_the_leader() -> None:
    assert _role(prep=True, onset=Fraction(1)) is True
    assert _role(transposition=-1, onset=Fraction(1)) is True
    assert _role(sequence=2, onset=Fraction(1)) is True
