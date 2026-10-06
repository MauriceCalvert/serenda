"""The recording tracer (`tracer_recording.RecordingTracer`, his R17): every `Tracer` call is held, nothing reaches
another tracer until `replay`, and `replay` issues the calls in the order they were made. The REJECT half -- a refused
substitute's recorded plan reaches no trace -- is `driver_weave_test.check_only_the_playing_substitutes_plan_reaches_the_trace`."""
import inspect

from tracer import Tracer
from tracer_recording import RecordingTracer


class _Calls:
    """A target tracer that keeps every call it receives, by method name."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, tuple[object, ...]]] = []

    def __getattr__(self, name: str):
        return lambda *args: self.calls.append((name, args))


def check_every_protocol_method_is_recorded() -> None:
    protocol = {n for n, _ in inspect.getmembers(Tracer, inspect.isfunction) if not n.startswith("_")}
    assert protocol <= set(dir(RecordingTracer)), protocol - set(dir(RecordingTracer))


def check_replay_issues_the_calls_in_order() -> None:
    rec = RecordingTracer()
    rec.trace_decision("L1 one")
    rec.trace_plan(plan="p", affect="a", tempo=90, metre=(4, 4))
    rec.trace_register(["r"])
    rec.trace_decision("L1 two")
    target = _Calls()
    rec.replay(target)
    assert target.calls == [("trace_decision", ("L1 one",)), ("trace_plan", ("p", "a", 90, (4, 4))),
                            ("trace_register", (["r"],)), ("trace_decision", ("L1 two",))], target.calls
