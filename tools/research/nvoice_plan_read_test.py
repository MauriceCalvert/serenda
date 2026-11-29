"""tools/research/nvoice_plan_read: the recorder, the refusal record and the chain's refusal capture.

No compose, and no real plan is built: the chain is exercised up to the pair stage, where a
patched `_draw_pair` stands in for the engine refusing, so the capture is proved on HEAD's own resolve and
scoring and nothing heavier. The plan mirror itself is proved by the confirming compose (build plan sec 4).
Falsifiers (E007): an AssertionError raised outside the engine, an unknown stage, any non-assertion
exception, and an overlay naming a key plan_read states itself are each REFUSED, never recorded as a census
refusal. No genre is named here (M010): the chain's
vehicle is the first plan of the live census population, the plans `plan_read` exists to build.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_plan_read as npr  # noqa: E402
from nvoice_code_state import REPO  # noqa: E402
from nvoice_plan_population_load import load_plan_population  # noqa: E402
from theory.harmony_scale import parse_key  # noqa: E402

GENRE, SEED, _KEY = load_plan_population(REPO / "data" / "mined" / "nvoice" / "plan_census_2v")[0]


def _engine_refusal() -> AssertionError:
    """A real L030-shaped refusal raised in src/ (an unknown key root)."""
    with pytest.raises(AssertionError) as info:
        parse_key("H")
    return info.value


def _source_line(raised_at: str) -> str:
    path, line = raised_at.rsplit(":", 1)
    return (REPO / path).read_text(encoding="utf-8").splitlines()[int(line) - 1]


def check_the_recorder_keeps_both_channels_in_order() -> None:
    rec = npr.Recorder()
    rec.trace_decision("L2b Break plan from x: flat")
    rec.trace_register(["R4 Ladder entry: 2 violations", "R4 Ladder rung 1: 0 residual"])
    rec.trace_tree(None, legend="")   # every other channel stays a no-op
    assert rec.lines == [(npr.TRACE_DECISION, "L2b Break plan from x: flat"),
                         (npr.TRACE_REGISTER, "R4 Ladder entry: 2 violations"),
                         (npr.TRACE_REGISTER, "R4 Ladder rung 1: 0 residual")]


def check_an_engine_refusal_is_recorded_with_its_raising_line() -> None:
    got = npr.refusal_of(stage="plan", exc=_engine_refusal())
    assert (got.stage, got.type, got.message_first_line) == ("plan", "AssertionError", "Unknown key root: 'H'")
    assert got.raised_at.startswith("src/theory/harmony_scale.py:")
    assert "assert root in KEY_PC" in _source_line(got.raised_at), "raised_at names the frame that RAISED"


def check_an_assertion_raised_outside_the_engine_is_refused() -> None:
    """A tool's (or a library's) assert is a defect, never an engine refusal to count."""
    with pytest.raises(AssertionError) as info:
        assert False, "a tool's own assert"
    with pytest.raises(AssertionError, match="not an engine refusal"):
        npr.refusal_of(stage="plan", exc=info.value)


def check_an_unknown_stage_is_refused() -> None:
    with pytest.raises(AssertionError, match="is not one of"):
        npr.refusal_of(stage=npr.DONE, exc=_engine_refusal())


def check_an_unraised_assertion_is_refused() -> None:
    with pytest.raises(AssertionError, match="never raised"):
        npr.refusal_of(stage="plan", exc=AssertionError("constructed, not raised"))


def check_a_refusal_keeps_what_was_built_before_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """The engine refusing at the pair draw: the brief, scoring and model are kept, the pair and plan are
    not reached, and the line the draw traced before refusing is in the recorder the chain handed it."""
    def refusing_draw(*, model: object, brief: object, tracer: npr.Recorder) -> None:
        tracer.trace_decision("L1 Subject: fixture")
        parse_key("H")

    monkeypatch.setattr(npr, "_draw_pair", refusing_draw)
    got = npr.plan_read(GENRE, SEED, None)
    assert got.stage_reached == "pair" and got.refusal is not None and got.refusal.stage == "pair"
    assert got.refusal.raised_at.startswith("src/theory/harmony_scale.py:")
    assert got.brief is not None and got.brief.genre == GENRE and got.brief.seed == SEED
    assert got.scoring is not None and got.model is not None and got.pair is None and got.plan is None
    assert got.trace == ((npr.TRACE_DECISION, "L1 Subject: fixture"),)


def check_a_forced_key_reaches_the_brief(monkeypatch: pytest.MonkeyPatch) -> None:
    def refusing_draw(*, model: object, brief: object, tracer: npr.Recorder) -> None:
        parse_key("H")

    monkeypatch.setattr(npr, "_draw_pair", refusing_draw)
    got = npr.plan_read(GENRE, SEED, "Dm")
    assert got.brief is not None and got.brief.home_key == "Dm" and got.home_key == "Dm"


def check_an_overlay_reaches_the_brief(monkeypatch: pytest.MonkeyPatch) -> None:
    """The overlay is merged into the brief: a slice name no genre declares arrives on the resolved brief, and
    the same read without it keeps the genre's own (falsifiable: an ignored overlay leaves the two equal)."""
    def refusing_draw(*, model: object, brief: object, tracer: npr.Recorder) -> None:
        parse_key("H")

    monkeypatch.setattr(npr, "_draw_pair", refusing_draw)
    got = npr.plan_read(GENRE, SEED, None, overlay={"register_slice": "overlay_probe"})
    plain = npr.plan_read(GENRE, SEED, None)
    assert got.brief is not None and got.brief.register_slice == "overlay_probe"
    assert plain.brief is not None and plain.brief.register_slice != "overlay_probe"


@pytest.mark.parametrize("key", npr.OVERLAY_REFUSED)
def check_an_overlay_naming_a_stated_key_is_refused(key: str) -> None:
    """The genre, seed and home key are plan_read's own arguments: an overlay naming one is a caller's defect,
    refused before the chain (so never recorded as an engine refusal)."""
    with pytest.raises(AssertionError, match=f"the overlay names \\['{key}'\\]"):
        npr.plan_read(GENRE, SEED, None, overlay={key: "C"})


def check_raised_at_names_the_engine_frame_and_refuses_a_tool_frame() -> None:
    assert npr.raised_at(_engine_refusal()).startswith("src/theory/harmony_scale.py:")
    with pytest.raises(AssertionError) as info:
        assert False, "a tool's own assert"
    with pytest.raises(AssertionError, match="not an engine refusal"):
        npr.raised_at(info.value)


def check_a_non_assertion_exception_propagates(monkeypatch: pytest.MonkeyPatch) -> None:
    """A TypeError is a defect to fix at source, never a counted refusal."""
    def broken_draw(*, model: object, brief: object, tracer: npr.Recorder) -> None:
        raise TypeError("fixture defect")

    monkeypatch.setattr(npr, "_draw_pair", broken_draw)
    with pytest.raises(TypeError, match="fixture defect"):
        npr.plan_read(GENRE, SEED, None)


def check_an_unknown_genre_propagates_rather_than_counting() -> None:
    with pytest.raises(FileNotFoundError):
        npr.plan_read("no_such_genre", 1, None)


def _past_the_register(monkeypatch: pytest.MonkeyPatch, lines: object, episodes: object = None) -> None:
    """The chain's builders past `resolve` replaced by stand-ins (no plan is built): the pair, the plan and the
    register plan are tokens, *lines* stands for `plan_spun_lines`, and *episodes* for `plan_episode_lines` (by
    default the identity: the episodes stage hands the lined plan on)."""
    monkeypatch.setattr(npr, "_draw_pair", lambda *, model, brief, tracer: "pair")
    monkeypatch.setattr(npr.formal_planner, "plan", lambda **_kwargs: "planned")
    monkeypatch.setattr(npr, "attach_register_plan", lambda **_kwargs: "registered")
    monkeypatch.setattr(npr, "plan_spun_lines", lines)
    monkeypatch.setattr(npr, "plan_episode_lines", episodes or (lambda *, plan, **_kwargs: plan))


def check_the_lines_stage_plans_the_line_after_the_register_plan(monkeypatch: pytest.MonkeyPatch) -> None:
    """figure_memory.md S3.5: stage `lines` follows `register` and hands the register plan to `plan_spun_lines`, as
    compose does; the plan read is fill 2's."""
    handed: list[object] = []

    def lines(*, plan: object, scoring: object, brief: object) -> str:
        handed.append(plan)
        return "lined"

    _past_the_register(monkeypatch, lines)
    planned = npr.plan_read(GENRE, SEED, None)
    assert (planned.stage_reached, planned.plan, handed) == (npr.DONE, "lined", ["registered"])
    assert npr.STAGES[-3:] == ("register", "lines", "episode_lines")


def check_the_episode_lines_stage_realises_the_episodes_of_the_lined_plan(monkeypatch: pytest.MonkeyPatch) -> None:
    """M3a: stage `episode_lines` follows `lines` and hands the lined plan, the pair and the model to
    `plan_episode_lines`, as compose does; a refusal raised there is recorded at that stage, the lined plan kept."""
    handed: list[tuple[object, object]] = []

    def episodes(*, plan: object, pair: object, **_kwargs: object) -> str:
        handed.append((plan, pair))
        return "realised"

    _past_the_register(monkeypatch, lambda **_kwargs: "lined", episodes)
    planned = npr.plan_read(GENRE, SEED, None)
    assert (planned.stage_reached, planned.plan, handed) == (npr.DONE, "realised", [("lined", "pair")])

    def refusing(**_kwargs: object) -> None:
        parse_key("H")

    _past_the_register(monkeypatch, lambda **_kwargs: "lined", refusing)
    got = npr.plan_read(GENRE, SEED, None)
    assert got.refusal is not None and got.refusal.stage == "episode_lines" and got.plan == "lined"


def check_a_refusal_at_the_lines_stage_is_recorded_there(monkeypatch: pytest.MonkeyPatch) -> None:
    """An engine refusal raised by `plan_spun_lines` is stage `lines`, the register plan kept."""
    def refusing(*, plan: object, scoring: object, brief: object) -> None:
        parse_key("H")

    _past_the_register(monkeypatch, refusing)
    got = npr.plan_read(GENRE, SEED, None)
    assert got.stage_reached == "lines" and got.refusal is not None and got.refusal.stage == "lines"
    assert got.plan == "registered"


def check_a_tally_counts_each_value_under_its_text_and_a_null_under_the_null_key() -> None:
    """The one count table every census summary writes (ladder, candidates, solo): YAML-safe text keys, sorted."""
    assert npr.tally(["b", None, "a", "b", 3]) == {"3": 1, "a": 1, "b": 2, npr.NULL_KEY: 1}
    assert npr.tally([]) == {} and list(npr.tally(["b", "a"])) == ["a", "b"]
