"""A refused compose still writes its .trace (D003, #0377).

The engine refuses a piece by raising: L030 makes an infeasible episode rep an `assert` at source,
and the planner, the gate and the writers assert their own preconditions the same way (L021). The
raise is the whole signal -- there is no return value to read -- and it unwinds `compose` before
`tracer.write`, so the plan and every decision the tracer had buffered for the refused piece were
lost with it, and the refusal could not be read without re-running under a debugger.

`writes_trace_on_refusal` wraps the driver's entry point. When the compose raises after starting its
own tracer, that tracer's .trace is written where the run would have written it, followed by a
`Refused:` block -- the exception type, then its message one indented line per line, the `Faults:`
convention -- and the exception is re-raised unchanged. The block is appended to the written file,
so it closes the document in both trace modes (the flat lines and a device model's tree, which
discards the flat lines). A compose that raises BEFORE starting its tracer (a brief or scoring
refusal) has no trace of its own and writes nothing: the process-wide tracer is then still the
previous run's, and must never be overwritten with a refusal that is not its own.

L001: the one try block here is justified on its line. A refusal signals only by raising, so
catching it and re-raising is the only way to act on it; nothing is swallowed and no output is
degraded (L021, L030). Wrapping the entry point, rather than a try inside `compose`, keeps the seam
out of the orchestration and covers every caller of the driver (the CLI batch, publish, the survey).
"""
from __future__ import annotations

import functools
from collections.abc import Callable
from pathlib import Path
from typing import ParamSpec, TypeVar

from driver_prize_frames import SubjectFrameRefused
from tracer import PipelineTracer, get_tracer

_Params = ParamSpec("_Params")
_Result = TypeVar("_Result")


def writes_trace_on_refusal(compose: Callable[_Params, _Result]) -> Callable[_Params, _Result]:
    """Wrap *compose* so a compose that raises after starting its tracer still writes its .trace,
    closed by the refusal, and re-raises (module docstring)."""

    @functools.wraps(wrapped=compose)
    def guarded(*args: _Params.args, **kwargs: _Params.kwargs) -> _Result:
        prior: PipelineTracer = get_tracer()
        try:  # lawcheck: L001 a refusal signals only by raising (L030); its .trace must still be written (D003); re-raised unchanged
            return compose(*args, **kwargs)
        except Exception as refusal:
            if kwargs.get("_draft_artifacts", True) or not isinstance(refusal, SubjectFrameRefused):
                _write_refused_trace(prior=prior, refusal=refusal)
            raise

    return guarded


def _write_refused_trace(*, prior: PipelineTracer, refusal: Exception) -> None:
    """Write the refused compose's .trace and close it with the refusal. *prior* is the process
    tracer from before the compose: `compose` starts a fresh one (driver_pipeline._start_tracer ->
    reset_tracer), so the same object means it never started its own and there is nothing to write.
    Nothing is written either when tracing is off or the compose has no output directory."""
    tracer: PipelineTracer = get_tracer()
    if tracer is prior:
        return
    path: Path | None = tracer.write()
    if path is None:
        return
    lines: str = "".join(f"  {line}\n" for line in str(refusal).splitlines())
    with path.open(mode="a", encoding="utf-8") as trace_file:
        trace_file.write(f"Refused: {type(refusal).__name__}\n{lines}")
