"""Canon progress that survives a run which never FINISHES (L031's D003 corollary).

`tracer.trace_decision` accumulates into `PipelineTracer._lines` and serialises when the compose
ENDS, so a canon whose draw grinds through forty exhausted node budgets writes nothing at all: the
lines that would explain it die with the process. That is how a slow solve and a deadlock came to
look identical -- twice in one afternoon, both times costing a debugger session to tell apart
(2026-09-05). Instrumenting the draw was not enough; the instrument has to be READABLE while the
thing it measures is still running.

So a progress line goes to BOTH sinks: the tracer, which keeps it in the `.trace` beside the piece
for the record, and the logger, which puts it on the console the instant it happens (`compose.py`
configures INFO, and `PYTHONUNBUFFERED=1` makes it immediate). One function, so the two sinks cannot
drift apart and no call site has to remember both (A007).

Only the canon's own long search reports here. This is not a general "log everything" seam: a line
earns its place by being the one an operator would need while WAITING -- which subject was refused
and why, how big the domain is, and how much of the budget a refusal actually spent.
"""

import logging

from tracer import Tracer

_logger: logging.Logger = logging.getLogger(__name__)


def progress(*, tracer: Tracer, line: str) -> None:
    """Report `line` to the trace (for the record) and to the console (for the wait)."""
    tracer.trace_decision(line)
    _logger.info(line)
